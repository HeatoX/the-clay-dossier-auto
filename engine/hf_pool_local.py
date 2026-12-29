"""Thread-safe HuggingFace ZeroGPU token pool for Cardboard Cosmos.

Reads tokens in priority order (never logs or prints raw secrets):
1. HF_TOKENS environment variable (JSON array, comma, or newline separated)
2. Local ./hf_tokens.json
3. Read-only fallback to ZukuBum's existing 05_PANEL_BOT/hf_tokens.json
"""
from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path
from typing import Any, Callable, List, Optional, Tuple

from gradio_client import Client

_ROOT = Path(__file__).resolve().parents[1]
_TOKEN_RE = re.compile(r"hf_[A-Za-z0-9]{25,60}")
_WAIT_HMS_RE = re.compile(r"(\d+):(\d{2}):(\d{2})")
_WAIT_MIN_RE = re.compile(r"(\d+)\s*(?:min|minute)", re.I)
_WAIT_SEC_RE = re.compile(r"(\d+)\s*(?:sec|second|s\b)", re.I)

_FALLBACK_POOL_FILE = (
    _ROOT.parents[1]
    / "01_YOUTUBE_PROYECTO_1_ES"
    / "03_ZukuBum_Kids"
    / "05_PANEL_BOT"
    / "hf_tokens.json"
)

_LOCK = threading.RLock()
_TOKENS_CACHE: Optional[List[str]] = None
_COOLDOWNS: dict[str, float] = {}
_CLIENT_CACHE: dict[Tuple[str, str], Client] = {}
_RR_CURSOR = 0


def _mask(tok: Optional[str]) -> str:
    if not tok:
        return "anon"
    return f"tok#{abs(hash(tok)) % 1000:03d}"


def _extract_tokens(raw_text: str) -> List[str]:
    found: List[str] = []
    for m in _TOKEN_RE.findall(raw_text or ""):
        if m not in found:
            found.append(m)
    return found


def load_tokens() -> List[str]:
    """Load unique HF tokens without writing or exposing secrets."""
    global _TOKENS_CACHE
    with _LOCK:
        if _TOKENS_CACHE is not None:
            return list(_TOKENS_CACHE)
        tokens: List[str] = []
        env_raw = os.getenv("HF_TOKENS", "").strip()
        if env_raw:
            for t in _extract_tokens(env_raw):
                if t not in tokens:
                    tokens.append(t)
        for path in (_ROOT / "brain" / "hf_tokens.json", _ROOT / "hf_tokens.json", _FALLBACK_POOL_FILE):
            if path.is_file():
                try:
                    raw = path.read_text(encoding="utf-8", errors="ignore")
                    try:
                        parsed = json.loads(raw)
                        if isinstance(parsed, dict) and isinstance(parsed.get("tokens"), list):
                            for item in parsed["tokens"]:
                                s = item.get("token", "") if isinstance(item, dict) else str(item)
                                for t in _extract_tokens(s):
                                    if t not in tokens:
                                        tokens.append(t)
                        elif isinstance(parsed, list):
                            for item in parsed:
                                s = item.get("token", "") if isinstance(item, dict) else str(item)
                                for t in _extract_tokens(s):
                                    if t not in tokens:
                                        tokens.append(t)
                        else:
                            for t in _extract_tokens(raw):
                                if t not in tokens:
                                    tokens.append(t)
                    except json.JSONDecodeError:
                        for t in _extract_tokens(raw):
                            if t not in tokens:
                                tokens.append(t)
                except Exception:
                    continue
        _TOKENS_CACHE = tokens
        return list(tokens)


def token_count() -> int:
    return len(load_tokens())


def _cooldown_seconds(err_txt: str) -> int:
    low = (err_txt or "").lower()
    if any(k in low for k in ("401", "unauthorized", "invalid token", "invalid credentials", "forbidden", "403")):
        return 600
    # Transient Space pause/network error should NOT penalize the token
    if any(
        k in low
        for k in (
            "paused", "sleeping", "runtime_error", "failed to allocate",
            "could not build", "connection error", "timeout", "read timed out",
            "remote disconnected", "ssl", "502", "503", "504",
        )
    ):
        return 0
    is_quota = any(
        k in low
        for k in (
            "quota", "zerogpu", "exceeded", "rate limit", "429", "too many requests",
            "try again in", "daily limit", "sign-up", "subscribe to pro", "upgrade to pro", "pro account",
        )
    )
    if not is_quota:
        return 0
    m = _WAIT_HMS_RE.search(err_txt)
    if m:
        return max(60, min(600, int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + 15))
    m2 = _WAIT_MIN_RE.search(err_txt)
    if m2:
        return max(60, min(600, int(m2.group(1)) * 60 + 15))
    m3 = _WAIT_SEC_RE.search(err_txt)
    if m3:
        return max(30, min(600, int(m3.group(1)) + 12))
    return 240


def _candidate_tokens() -> List[Optional[str]]:
    global _RR_CURSOR
    with _LOCK:
        tokens = load_tokens()
        if not tokens:
            return [None]
        now = time.time()
        start = _RR_CURSOR % len(tokens)
        _RR_CURSOR = (_RR_CURSOR + 1) % len(tokens)
        ordered = [tokens[(start + i) % len(tokens)] for i in range(len(tokens))]
        healthy = [t for t in ordered if _COOLDOWNS.get(t, 0.0) <= now]
        cooling = sorted(
            [t for t in ordered if _COOLDOWNS.get(t, 0.0) > now],
            key=lambda x: _COOLDOWNS.get(x, 0.0),
        )
        return healthy + cooling + [None]


def _get_client(space_id: str, token: Optional[str]) -> Client:
    key = (space_id, token or "")
    with _LOCK:
        cli = _CLIENT_CACHE.get(key)
    if cli is None:
        cli = Client(space_id, token=token or None, verbose=False)
        with _LOCK:
            if len(_CLIENT_CACHE) >= 48:
                _CLIENT_CACHE.pop(next(iter(_CLIENT_CACHE)), None)
            _CLIENT_CACHE[key] = cli
    return cli


def _drop_client(space_id: str, token: Optional[str]) -> None:
    key = (space_id, token or "")
    with _LOCK:
        _CLIENT_CACHE.pop(key, None)


def run_zerogpu(
    space_id: str,
    fn: Callable[[Client], Any],
    max_attempts: int = 10,
    on_rotate: Optional[Callable[[str], None]] = None,
) -> Tuple[Any, str]:
    """Execute a Gradio Space call rotating healthy HF tokens automatically."""
    candidates = _candidate_tokens()
    last_err: Optional[Exception] = None
    attempts = 0
    for tok in candidates:
        if attempts >= max_attempts:
            break
        attempts += 1
        label = _mask(tok)
        try:
            cli = _get_client(space_id, tok)
            result = fn(cli)
            with _LOCK:
                if tok:
                    _COOLDOWNS.pop(tok, None)
            return result, label
        except Exception as exc:
            last_err = exc
            err_txt = str(exc)
            cd = _cooldown_seconds(err_txt)
            if cd > 0 and tok:
                with _LOCK:
                    _COOLDOWNS[tok] = time.time() + cd
            # Drop stale client on connection/auth errors
            low = err_txt.lower()
            if any(k in low for k in ("connection", "timeout", "closed", "401", "403", "502", "503", "504", "paused")):
                _drop_client(space_id, tok)
            # If the Space itself is down/paused or missing API endpoint, stop rotating tokens on this Space
            if any(k in low for k in ("space is paused", "no api named", "could not build", "runtime_error", "does not exist")):
                break
            if on_rotate:
                short_err = err_txt.replace("\n", " ")[:70]
                on_rotate(f"{label} failed ({short_err}) -> rotating")
    raise RuntimeError(f"ZeroGPU {space_id} exhausted after {attempts} attempts: {last_err}")
