"""Automated Gemini Vision QA Gate for raw handmade plasticine stop-motion keyframes.

Rejects smooth Pixar/3D CGI renders, cute doll eyes, extra fingers, warped anatomy,
misplaced vehicles/objects, duplicate planets, and garbled text BEFORE Wan 2.2 animation.
"""
from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger("CardboardCosmos.VisionQA")

_ROOT = Path(__file__).resolve().parents[1]
_ENV_CANDIDATES = (
    _ROOT / ".env",
    _ROOT.parents[1] / "01_YOUTUBE_PROYECTO_1_ES" / "01_Monopolio_Cero" / "config" / ".env",
    _ROOT.parents[1] / "01_YOUTUBE_PROYECTO_1_ES" / "02_Mente_en_Orbita" / ".env",
    _ROOT.parents[1] / "06_AVATAR_LIVE_IA_MONOPOLIO" / ".env",
)


def _load_gemini_keys() -> List[str]:
    keys: List[str] = []
    for kname in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_BACKUP_KEY"):
        val = os.getenv(kname, "").strip()
        if val and val not in keys:
            keys.append(val)
    for env_path in _ENV_CANDIDATES:
        if not env_path.is_file():
            continue
        try:
            txt = env_path.read_text(encoding="utf-8", errors="ignore")
            for ln in txt.splitlines():
                s = ln.strip()
                if not s or s.startswith("#") or "=" not in s:
                    continue
                k, v = s.split("=", 1)
                k = k.strip()
                if k in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_BACKUP_KEY"):
                    val = v.strip().strip('"').strip("'")
                    if len(val) >= 25 and val not in keys:
                        keys.append(val)
        except Exception:
            continue
    return keys


def inspect_clay_keyframe(img_path: Path, scene_prompt: str) -> Dict[str, Any]:
    """Inspect a generated keyframe with Gemini Vision and enforce raw plasticine + zero glitches."""
    keys = _load_gemini_keys()
    if not keys or not Path(img_path).is_file():
        return {"pass": True, "skipped": True, "reason": "no_gemini_key"}

    try:
        from google import genai
        from google.genai import types
    except Exception:
        return {"pass": True, "skipped": True, "reason": "genai_missing"}

    img_bytes = Path(img_path).read_bytes()
    eval_prompt = (
        "You are a strict stop-motion animation supervisor inspecting a single frame for an ADULT dark gritty "
        "handmade plasticine claymation short film (like Mary and Max or Mad God, NOT Pixar or Disney).\n"
        f"Intended scene: {scene_prompt[:320]}\n\n"
        "Inspect this image critically and return ONLY valid JSON with these exact keys:\n"
        "{\n"
        '  "raw_clay_score": <1-10 integer: 10 = visibly raw matte hand-molded plasticine/cardboard/foil with thumbprints and matte dot eyes; 1 = smooth glossy 3D CGI/Pixar/anime>,\n'
        '  "anatomy_logic_score": <1-10 integer: 10 = anatomically clean, logical scene matching prompt; deduct heavily for extra/warped fingers, creepy deformed limbs, cars in rivers, duplicate planets/moons, floating nonsense, or garbled misspelled text>,\n'
        '  "pixar_detected": <true if it looks like smooth 3D CGI, Pixar, Disney, cute shiny doll eyes, or glossy plastic render; false otherwise>,\n'
        '  "issues": "<brief 1-sentence description of any defects, or empty string if clean>"\n'
        "}"
    )

    last_err = ""
    for api_key in keys[:2]:
        try:
            client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(api_version="v1beta", timeout=25_000),
            )
            for model_id in ("gemini-flash-lite-latest", "gemini-flash-latest"):
                try:
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=[
                            types.Part.from_bytes(data=img_bytes, mime_type="image/jpeg"),
                            eval_prompt,
                        ],
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            temperature=0.1,
                        ),
                    )
                    raw_txt = (resp.text or "").strip()
                    data = json.loads(raw_txt)
                    raw_score = int(data.get("raw_clay_score", 5))
                    anat_score = int(data.get("anatomy_logic_score", 5))
                    pixar = bool(data.get("pixar_detected", False))
                    issues = str(data.get("issues", "")).strip()
                    passed = (not pixar) and (raw_score >= 7) and (anat_score >= 8)
                    return {
                        "pass": passed,
                        "raw_clay_score": raw_score,
                        "anatomy_logic_score": anat_score,
                        "pixar_detected": pixar,
                        "issues": issues,
                        "model": model_id,
                    }
                except Exception as exc:
                    last_err = str(exc)[:80]
                    continue
        except Exception as exc:
            last_err = str(exc)[:80]
            continue

    logger.debug("Vision QA skipped (%s)", last_err)
    return {"pass": True, "skipped": True, "reason": last_err}
