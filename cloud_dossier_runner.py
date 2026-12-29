"""Cloud 100% Autonomous Runner ($0) — THE CLAY DOSSIER (@TheClayDossier).

Produces true documented historical cases rebuilt in raw 12 FPS stop-motion plasticine & cardboard,
uploads Shorts (9:16) and Long Documentaries (16:9, 8-10 min) to YouTube, and sends Telegram alerts.
"""
from __future__ import annotations

import argparse
import datetime
import html
import json
import logging
import os
import re
import sys
import time
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus

import requests

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("ClayDossier.Runner")

STATE_FILE = ROOT / "brain" / "state.json"
TOKEN_FILE = ROOT / "brain" / "youtube_token.json"


def _load_state() -> Dict[str, Any]:
    if STATE_FILE.is_file():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"case_counter": 0, "used_cases": [], "last_pillar_idx": -1, "published_urls": {}, "history": []}


def _save_state(state: Dict[str, Any]) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    state["history"] = state.get("history", [])[-300:]
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def _slugify(text: str) -> str:
    clean = unicodedata.normalize("NFKD", text or "case").encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-zA-Z0-9]+", "_", clean).strip("_")[:48] or "case_file"


def _send_telegram(message_html: str) -> bool:
    bot_tok = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.getenv("TELEGRAM_CHAT_ID", "").strip()
    if not bot_tok or not chat_id:
        logger.info("Telegram secrets not set; skipping alert.")
        return False
    for att, wait_s in enumerate((0, 3, 6), start=1):
        if wait_s:
            time.sleep(wait_s)
        try:
            r = requests.post(
                f"https://api.telegram.org/bot{bot_tok}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": message_html,
                    "parse_mode": "HTML",
                    "disable_web_page_preview": False,
                },
                headers={"Connection": "close"},
                timeout=(15, 30),
            )
            if r.status_code == 200:
                return True
            logger.warning("Telegram API intento %d/3 returned HTTP %d", att, r.status_code)
        except Exception as exc:
            logger.warning("Telegram alert intento %d/3 error: %s", att, exc)
    return False


def _compute_publish_at_iso(mode: str, now_utc: Optional[datetime.datetime] = None) -> Optional[str]:
    """Return YouTube ISO publishAt for US/UK peak hours (17:00 UTC Shorts = 1 PM VET, 21:00 UTC Longs = 5 PM VET)."""
    now = now_utc or datetime.datetime.now(datetime.timezone.utc)
    if now.tzinfo is None:
        now = now.replace(tzinfo=datetime.timezone.utc)
    target_h = 17 if mode == "short" else 21
    target = now.replace(hour=target_h, minute=0, second=0, microsecond=0)
    if target >= now + datetime.timedelta(minutes=15):
        return target.strftime("%Y-%m-%dT%H:%M:%SZ")
    return None


def _append_ebay_affiliate(desc: str, case_title: str) -> str:
    """Appends dynamic eBay Partner Network (EPN) search link & FTC disclosure (idempotent)."""
    if "campid=5338932253" in (desc or ""):
        return desc
    clean_q = re.sub(r"[^A-Za-z0-9\s\-]", " ", case_title or "")
    clean_q = re.sub(r"\s+", " ", clean_q).strip()[:65]
    q = f"{clean_q} book".strip()
    url = (
        f"https://www.ebay.com/sch/i.html?_nkw={quote_plus(q)}"
        "&mkcid=1&mkrid=711-53200-19255-0&siteid=0&campid=5338932253"
        "&customid=clay-dossier&toolid=10001&mkevt=1"
    )
    block = (
        "📚 Explore books & historical collectibles on this case (eBay):\n"
        f"👉 {url}\n\n"
        "Disclosure: When you click on links to eBay in this description and make a purchase, "
        "this channel may earn a commission through the eBay Partner Network (at no extra cost to you)."
    )
    return ((desc or "").strip() + "\n\n" + block).strip()


def _upload_to_youtube(
    video_path: Path,
    title: str,
    description: str,
    tags: List[str],
    thumbnail_path: Optional[Path] = None,
    privacy: str = "public",
    is_short: bool = False,
    publish_at_iso: Optional[str] = None,
) -> str:
    if not TOKEN_FILE.is_file() or TOKEN_FILE.stat().st_size < 20:
        logger.warning("Missing %s — video produced locally, skipping YouTube upload.", TOKEN_FILE)
        return ""

    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload

    creds = Credentials.from_authorized_user_file(str(TOKEN_FILE))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        TOKEN_FILE.write_text(creds.to_json(), encoding="utf-8")

    yt = build("youtube", "v3", credentials=creds)
    status_body: Dict[str, Any] = {
        "privacyStatus": privacy,
        "selfDeclaredMadeForKids": False,
    }
    if publish_at_iso and privacy == "public":
        # YouTube Data API v3 requires privacyStatus='private' when setting publishAt
        status_body["privacyStatus"] = "private"
        status_body["publishAt"] = publish_at_iso
        logger.info("Scheduled peak-hour YouTube premiere: %s", publish_at_iso)

    body = {
        "snippet": {
            "title": title[:99],
            "description": description[:4900],
            "tags": [str(t)[:40] for t in tags[:18]],
            "categoryId": "24",
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": status_body,
    }
    media = MediaFileUpload(str(video_path), chunksize=8 * 1024 * 1024, resumable=True, mimetype="video/mp4")
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid_id = resp["id"]
    url = f"https://youtube.com/shorts/{vid_id}" if is_short else f"https://youtu.be/{vid_id}"
    logger.info("Uploaded to YouTube: %s", url)

    if not is_short and thumbnail_path and thumbnail_path.is_file():
        try:
            yt.thumbnails().set(
                videoId=vid_id,
                media_body=MediaFileUpload(str(thumbnail_path), mimetype="image/jpeg"),
            ).execute()
            logger.info("Custom thumbnail set for %s", vid_id)
        except Exception as exc:
            logger.warning("Thumbnail skipped (phone verification may be needed): %s", str(exc)[:140])

    return url


def main() -> None:
    parser = argparse.ArgumentParser(description="The Clay Dossier — Autonomous True-Case Studio")
    parser.add_argument("--mode", choices=["short", "long"], default="short")
    parser.add_argument("--title", type=str, default="")
    parser.add_argument("--upload-youtube", action="store_true")
    parser.add_argument("--privacy", choices=["public", "unlisted", "private"], default=os.getenv("YOUTUBE_PRIVACY", "public"))
    parser.add_argument("--publish-now", action="store_true", help="Skip peak-hour publishAt scheduling")
    parser.add_argument("--test-telegram", action="store_true")
    args = parser.parse_args()

    if args.test_telegram:
        ok = _send_telegram(
            "🕵️ <b>THE CLAY DOSSIER</b> — <i>Automatización Lista</i>\n"
            "✅ Alertas de Telegram conectadas correctamente.\n"
            "📅 <b>Agenda (UTC-4):</b> Shorts Lun/Mié/Vie/Sáb <b>03:00 AM</b> · Largo Dom <b>03:00 AM</b>.\n"
            "🔐 Solo falta crear el canal en YouTube y ejecutar <code>auth_dossier.py</code>."
        )
        print("TELEGRAM_TEST_OK" if ok else "TELEGRAM_TEST_FAILED")
        sys.exit(0 if ok else 1)

    t0 = time.time()
    mode = args.mode
    state = _load_state()
    case_num = int(state.get("case_counter", 0)) + 1

    try:
        from brain import cases_catalog
        from engine import v3_pipeline

        case_meta = cases_catalog.pick_next_case(state, forced_title=args.title)
        case_title = case_meta["title"]
        pillar = case_meta.get("pillar", "mysteries")
        logger.info("Selected Case File #%03d [%s/%s]: %s", case_num, mode.upper(), pillar, case_title)

        story = cases_catalog.build_case_storyboard(case_meta, mode=mode, case_num=case_num)
        out_dir = ROOT / "output" / f"CASE_{case_num:03d}_{mode.upper()}_{_slugify(case_title)}"

        if mode == "short":
            report = v3_pipeline.produce_v3_short(story, out_dir)
            video_file = Path(report["video"])
            thumb_file = None
            yt_title = (story.get("yt_title") or f"{case_title} — Case File #{case_num:03d} #Shorts")[:99]
            if "#short" not in yt_title.lower():
                yt_title = f"{yt_title[:90]} #Shorts"
            yt_desc = story.get("yt_description") or (
                f"🕵️ Case File #{case_num:03d}: {case_title}\n"
                f"{case_meta.get('hook', '')}\n\n"
                "Rebuilt frame by frame in raw handmade claymation & corrugated cardboard at 12 FPS.\n"
                "Subscribe to @TheClayDossier for new real cases every week.\n\n"
                "#Shorts #TrueStories #StopMotion #Claymation #TheClayDossier #History"
            )
            tags = list(story.get("tags") or []) + ["The Clay Dossier", "True Stories", "Stop Motion", "Claymation", "Shorts", pillar]
        else:
            report = v3_pipeline.produce_v3_long(story, out_dir)
            video_file = Path(report["video"])
            thumb_file = Path(report["thumbnail"]) if report.get("thumbnail") else None
            yt_title = (story.get("yt_title") or f"{case_title} | Full Claymation Documentary")[:99]
            yt_desc = story.get("yt_description") or (
                f"🕵️ THE CLAY DOSSIER — CASE FILE #{case_num:03d}: {case_title}\n\n"
                f"{case_meta.get('hook', '')}\n\n"
                "Every scene in this documentary was reconstructed in raw matte plasticine clay and corrugated cardboard at 12 FPS with layered physical Foley sound design.\n\n"
                "🔔 Subscribe to @TheClayDossier for weekly true escapes, extreme survival cases, and unsolved mysteries.\n\n"
                "#TrueStories #Documentary #StopMotion #Claymation #TheClayDossier"
            )
            tags = list(story.get("tags") or []) + ["The Clay Dossier", "Documentary", "True Stories", "Stop Motion", "Claymation", pillar]

        yt_desc = _append_ebay_affiliate(yt_desc, case_title)

        yt_url = ""
        publish_at_iso: Optional[str] = None
        if args.upload_youtube:
            if not args.publish_now and args.privacy == "public":
                publish_at_iso = _compute_publish_at_iso(mode)
            yt_url = _upload_to_youtube(
                video_file, yt_title, yt_desc, tags,
                thumbnail_path=thumb_file, privacy=args.privacy, is_short=(mode == "short"),
                publish_at_iso=publish_at_iso,
            )

        # Persist rotation memory only on success
        state["case_counter"] = case_num
        if case_title not in state.setdefault("used_cases", []):
            state["used_cases"].append(case_title)
        if yt_url:
            state.setdefault("published_urls", {})[case_title] = yt_url
        state.setdefault("history", []).append({
            "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "case_num": case_num,
            "mode": mode,
            "pillar": pillar,
            "title": case_title,
            "duration_sec": report.get("total_duration_sec"),
            "youtube": yt_url,
        })
        _save_state(state)

        dur_min = float(report.get("total_duration_sec") or 0) / 60.0
        elapsed_min = (time.time() - t0) / 60.0
        if yt_url:
            if publish_at_iso:
                vet_lbl = "1:00 PM VET" if mode == "short" else "5:00 PM VET"
                header = f"🕵️ <b>THE CLAY DOSSIER — {'SHORT' if mode == 'short' else 'DOCUMENTAL'} PROGRAMADO</b>"
                sched_line = f"\n📅 <b>Estreno programado:</b> {vet_lbl} ({publish_at_iso})"
            else:
                header = f"🕵️ <b>THE CLAY DOSSIER — {'SHORT' if mode == 'short' else 'DOCUMENTAL'} PUBLICADO</b>"
                sched_line = ""
            _send_telegram(
                f"{header}\n"
                f"📁 <b>Caso #{case_num:03d}:</b> {html.escape(case_title)}\n"
                f"⏱ <b>Duración:</b> {dur_min:.2f} min · <b>Render:</b> {elapsed_min:.1f} min{sched_line}\n"
                f"📺 <a href=\"{yt_url}\">Ver en YouTube</a>"
            )
        elif args.upload_youtube:
            _send_telegram(
                f"⚠️ <b>THE CLAY DOSSIER — Video listo sin subir</b>\n"
                f"📁 <b>Caso #{case_num:03d}:</b> {html.escape(case_title)} ({mode.upper()})\n"
                "🔐 Falta configurar <code>YOUTUBE_TOKEN_B64</code> (ejecuta <code>auth_dossier.py</code> tras crear el canal)."
            )
        else:
            _send_telegram(
                f"🎬 <b>THE CLAY DOSSIER — Render completado (sin subida)</b>\n"
                f"📁 <b>Caso #{case_num:03d}:</b> {html.escape(case_title)} ({mode.upper()}, {dur_min:.2f} min)"
            )
        logger.info("SUCCESS Case #%03d [%s] in %.1fs", case_num, mode.upper(), time.time() - t0)
    except Exception as exc:
        logger.exception("Fatal error in The Clay Dossier runner")
        _send_telegram(
            f"🚨 <b>ERROR en THE CLAY DOSSIER ({mode.upper()})</b>\n"
            f"<code>{html.escape(str(exc)[:300])}</code>"
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
