"""Video assembler for Cardboard Cosmos (9:16 Shorts & 16:9 Mid-Roll Long Anthologies)."""
from __future__ import annotations

import logging
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

logger = logging.getLogger("CardboardCosmos.Assembler")

ROOT = Path(__file__).resolve().parents[1]


def _get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    candidates = [
        Path(r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf"),
        Path(r"C:\Windows\Fonts\georgiab.ttf" if bold else r"C:\Windows\Fonts\georgia.ttf"),
        Path(r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for fp in candidates:
        if fp.is_file():
            try:
                return ImageFont.truetype(str(fp), size)
            except Exception:
                continue
    return ImageFont.load_default()


def _fit_font(
    draw: ImageDraw.ImageDraw,
    text: str,
    max_width: int,
    start_size: int,
    min_size: int = 28,
    bold: bool = True,
) -> ImageFont.FreeTypeFont:
    sz = start_size
    while sz >= min_size:
        f = _get_font(sz, bold=bold)
        bb = draw.textbbox((0, 0), text, font=f)
        if (bb[2] - bb[0]) <= max_width:
            return f
        sz -= 2
    return _get_font(min_size, bold=bold)


def _split_caption_chunks(text: str, max_words: int = 5) -> List[str]:
    words = (text or "").strip().split()
    chunks: List[str] = []
    cur: List[str] = []
    for w in words:
        cur.append(w)
        # Prefer natural punctuation breaks when chunk is at least 3 words
        if len(cur) >= max_words or (len(cur) >= 3 and w[-1:] in ".,;?!"):
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(cur) == 1:
            chunks[-1] = chunks[-1] + " " + cur[0]
        else:
            chunks.append(" ".join(cur))
    return chunks


def _ts_ass(sec: float) -> str:
    sec = max(0.0, sec)
    hh = int(sec // 3600)
    mm = int((sec % 3600) // 60)
    ss = sec % 60
    return f"{hh}:{mm:02d}:{ss:05.2f}"


def _ts_srt(sec: float) -> str:
    sec = max(0.0, sec)
    hh = int(sec // 3600)
    mm = int((sec % 3600) // 60)
    ss = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms >= 1000:
        ms = 999
    return f"{hh:02d}:{mm:02d}:{ss:02d},{ms:03d}"


def write_short_ass(timeline: List[Dict[str, Any]], out_ass: Path) -> Path:
    """Crisp readable vertical captions positioned safely above Shorts UI chrome."""
    header = (
        "[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 1\n\n"
        "[V4+ Styles]\n"
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
        "Alignment, MarginL, MarginR, MarginV, Encoding\n"
        "Style: Story,Segoe UI,54,&H00F4EEDF,&H00A8D6FF,&H00121010,&H90080707,1,0,0,0,100,100,0.5,0,1,4,2,2,84,84,355,1\n\n"
        "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n"
    )
    events: List[str] = []
    for entry in timeline:
        s0 = float(entry["speech_start"])
        s1 = float(entry["speech_end"])
        chunks = _split_caption_chunks(entry["text"], max_words=5)
        if not chunks:
            continue
        total_chars = sum(len(c) for c in chunks)
        cur = s0
        for ci, ch in enumerate(chunks):
            frac = len(ch) / max(1, total_chars)
            dur = (s1 - s0) * frac
            t_end = s1 if ci == len(chunks) - 1 else min(s1, cur + max(0.45, dur))
            safe = ch.replace("{", "").replace("}", "").replace("\\", "")
            events.append(f"Dialogue: 0,{_ts_ass(cur)},{_ts_ass(t_end)},Story,,0,0,0,,{safe}")
            cur = t_end
    out_ass.write_text(header + "\n".join(events) + "\n", encoding="utf-8")
    return out_ass


def write_srt(timeline: List[Dict[str, Any]], out_srt: Path) -> Path:
    blocks: List[str] = []
    idx = 1
    for entry in timeline:
        s0 = float(entry["speech_start"])
        s1 = float(entry["speech_end"])
        chunks = _split_caption_chunks(entry["text"], max_words=10)
        if not chunks:
            continue
        total_chars = sum(len(c) for c in chunks)
        cur = s0
        for ci, ch in enumerate(chunks):
            frac = len(ch) / max(1, total_chars)
            t_end = s1 if ci == len(chunks) - 1 else min(s1, cur + max(0.8, (s1 - s0) * frac))
            blocks.append(f"{idx}\n{_ts_srt(cur)} --> {_ts_srt(t_end)}\n{ch}\n")
            idx += 1
            cur = t_end
    out_srt.write_text("\n".join(blocks), encoding="utf-8")
    return out_srt


def _render_card_png(
    out_png: Path,
    width: int,
    height: int,
    kicker: str,
    title: str,
    footer: str = "",
    transparent_overlay: bool = False,
) -> Path:
    """Render minimalist A24/Laika-style cinema typography card or legible title overlay."""
    if transparent_overlay:
        im = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # Subtle frosted pill at upper-safe area for crisp contrast over ANY light background
        f_k = _get_font(26, bold=True)
        t_txt = title.upper()
        f_t = _fit_font(d, t_txt, width - 140, 74 if len(title) <= 16 else 58, min_size=30, bold=True)
        tw_box = d.textbbox((0, 0), t_txt, font=f_t)
        kw_box = d.textbbox((0, 0), kicker.upper(), font=f_k)
        pw = min(width - 90, max(tw_box[2] - tw_box[0], kw_box[2] - kw_box[0]) + 100)
        ph = 170
        x0 = (width - pw) // 2
        y0 = 165
        d.rounded_rectangle([x0, y0, x0 + pw, y0 + ph], radius=28, fill=(14, 11, 10, 178), outline=(235, 198, 130, 165), width=2)
        tb = d.textbbox((0, 0), t_txt, font=f_t)
        d.text(((width - (tb[2] - tb[0])) // 2, y0 + 26), t_txt, font=f_t, fill=(252, 245, 228, 255))
        k_txt = kicker.upper()
        kb = d.textbbox((0, 0), k_txt, font=f_k)
        d.text(((width - (kb[2] - kb[0])) // 2, y0 + 114), k_txt, font=f_k, fill=(235, 198, 130, 245))
        im.save(out_png, format="PNG")
        return out_png

    # Full-frame minimalist warm obsidian card
    im = Image.new("RGB", (width, height), (20, 16, 13))
    d = ImageDraw.Draw(im)
    # Delicate gold hairline frame
    pad = 48 if width > height else 36
    d.rectangle([pad, pad, width - pad, height - pad], outline=(110, 88, 62), width=2)

    cy = height // 2
    f_k = _get_font(28 if width > height else 30, bold=True)
    title_sz = 54 if len(title) > 26 else (60 if len(title) > 18 else 68)
    tt = title.upper()
    f_t = _fit_font(d, tt, width - 140, title_sz if width > height else min(64, title_sz + 4), min_size=28, bold=True)
    f_f = _get_font(24 if width > height else 26, bold=False)

    if kicker:
        kt = kicker.upper()
        kb = d.textbbox((0, 0), kt, font=f_k)
        d.text(((width - (kb[2] - kb[0])) // 2, cy - 108), kt, font=f_k, fill=(230, 190, 118))
    tb = d.textbbox((0, 0), tt, font=f_t)
    d.text(((width - (tb[2] - tb[0])) // 2, cy - 38), tt, font=f_t, fill=(250, 244, 232))
    # Subtle rule line
    d.line([(width // 2 - 120, cy + 56), (width // 2 + 120, cy + 56)], fill=(205, 166, 98), width=2)
    if footer:
        ft = footer.upper()
        fb = d.textbbox((0, 0), ft, font=f_f)
        d.text(((width - (fb[2] - fb[0])) // 2, cy + 78), ft, font=f_f, fill=(195, 184, 168))
    im.save(out_png, format="PNG")
    return out_png


def _render_card_clip(card_png: Path, out_mp4: Path, dur: float, width: int, height: int) -> Path:
    fd_in = min(0.55, dur * 0.25)
    fd_out = min(0.65, dur * 0.25)
    vf = (
        f"scale={width}:{height},fps=24,"
        f"fade=t=in:st=0:d={fd_in:.2f},fade=t=out:st={max(0.1, dur - fd_out):.2f}:d={fd_out:.2f},"
        "format=yuv420p"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-i", str(card_png),
            "-vf", vf, "-t", f"{dur:.3f}",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-an", str(out_mp4),
        ],
        check=True, timeout=60,
    )
    return out_mp4


def generate_thumbnail_16_9(hero_jpg: Path, title: str, out_jpg: Path) -> Path:
    """High-CTR A24/Laika miniature cinema thumbnail (1280x720)."""
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(hero_jpg).convert("RGB").resize((1280, 720), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(1.12)
    im = ImageEnhance.Color(im).enhance(1.14)

    ov = Image.new("RGBA", (1280, 720), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(360, 720):
        a = int(205 * ((y - 360) / 360.0))
        od.line([(0, y), (1280, y)], fill=(12, 9, 8, a))
    im = Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(im)

    # Top warm gold badge
    f_b = _get_font(24, bold=True)
    b_txt = "THE CLAY DOSSIER  •  TRUE CASE"
    bb = d.textbbox((0, 0), b_txt, font=f_b)
    d.rounded_rectangle([42, 34, 42 + (bb[2] - bb[0]) + 40, 82], radius=12, fill=(224, 174, 82))
    d.text((62, 43), b_txt, font=f_b, fill=(22, 16, 12))

    # Crisp headline (auto-fit width)
    t_txt = title.upper()
    f_t = _fit_font(d, t_txt, 1180, 62 if len(title) <= 28 else 52, min_size=28, bold=True)
    tb = d.textbbox((0, 0), t_txt, font=f_t)
    tx = max(44, (1280 - (tb[2] - tb[0])) // 2)
    ty = 588
    for dx in (-3, 0, 3):
        for dy in (-3, 0, 3):
            d.text((tx + dx, ty + dy), t_txt, font=f_t, fill=(10, 8, 6))
    d.text((tx, ty), t_txt, font=f_t, fill=(252, 245, 228))

    im.save(out_jpg, format="JPEG", quality=94)
    return out_jpg


def assemble_short(
    out_dir: Path,
    story: Dict[str, Any],
    scene_clips: List[Path],
    master_audio: Path,
    timeline: List[Dict[str, Any]],
    end_card_dur: float = 2.4,
) -> Path:
    """Assemble 1080x1920 9:16 Short with legible opening pill, exact synced captions & end card."""
    w, h = 1080, 1920
    work = out_dir / "_build"
    work.mkdir(parents=True, exist_ok=True)

    # End card clip
    end_png = _render_card_png(
        work / "end_short.png", w, h,
        kicker=story.get("end_kicker", "THE CLAY DOSSIER"),
        title=story["title"],
        footer=story.get("end_footer", "TRUE CASES  •  12 FPS STOP MOTION"),
    )
    end_clip = _render_card_clip(end_png, work / "end_short.mp4", end_card_dur, w, h)

    concat_txt = work / "concat_short.txt"
    all_clips = list(scene_clips) + [end_clip]
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in all_clips), encoding="utf-8")
    raw_vid = work / "raw_short.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_vid)],
        check=True, timeout=120,
    )

    # Legible opening title overlay pill (0.2s - 3.2s)
    title_png = _render_card_png(
        work / "title_ov.png", w, h,
        kicker=story.get("subtitle", "THE CLAY DOSSIER • 12 FPS"),
        title=story["title"],
        transparent_overlay=True,
    )
    ass_path = write_short_ass(timeline, out_dir / "captions_short.ass")
    esc_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")

    total_dur = sum(float(e["duration"]) for e in timeline) + end_card_dur
    final_mp4 = out_dir / "short_9_16.mp4"
    fc = (
        "[1:v]format=rgba,fade=t=in:st=0.25:d=0.4:alpha=1,fade=t=out:st=2.85:d=0.45:alpha=1[tov];"
        f"[0:v][tov]overlay=0:0:enable='between(t,0.2,3.4)',ass='{esc_ass}',"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(1.0, total_dur - 0.7):.2f}:d=0.7[vout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_vid), "-loop", "1", "-i", str(title_png), "-i", str(master_audio),
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "2:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", f"{total_dur:.2f}",
            str(final_mp4),
        ],
        check=True, timeout=300,
    )
    return final_mp4


def assemble_long(
    out_dir: Path,
    story: Dict[str, Any],
    scene_clips: List[Path],
    master_audio: Path,
    timeline: List[Dict[str, Any]],
    hero_keyframe: Path,
) -> Dict[str, Path]:
    """Assemble 1920x1080 16:9 mid-roll anthology with intro card, chapter cards, SRT sidecar & thumbnail."""
    w, h = 1920, 1080
    work = out_dir / "_build"
    work.mkdir(parents=True, exist_ok=True)

    intro_dur = float(story.get("intro_card_dur", 4.5))
    chap_dur = float(story.get("chapter_card_dur", 3.5))
    end_dur = float(story.get("end_card_dur", 5.0))
    chapters = story.get("chapters", [])

    ordered_clips: List[Path] = []

    # Intro title card
    intro_png = _render_card_png(
        work / "intro_card.png", w, h,
        kicker="THE CLAY DOSSIER PRESENTS",
        title=story["title"],
        footer=story.get("subtitle", "TRUE DOCUMENTED CASE FILE  •  12 FPS"),
    )
    ordered_clips.append(_render_card_clip(intro_png, work / "intro_card.mp4", intro_dur, w, h))

    # Interleave chapters & scene clips
    last_chap: Optional[int] = None
    chap_cards_inserted = 0
    for entry, clip in zip(timeline, scene_clips):
        ch_idx = entry.get("chapter")
        if ch_idx is not None and last_chap is not None and ch_idx != last_chap:
            ch = chapters[ch_idx] if ch_idx < len(chapters) else {"num": str(ch_idx + 1), "title": ""}
            cp_png = _render_card_png(
                work / f"chapter_{ch_idx}.png", w, h,
                kicker=f"CHAPTER {ch['num']}",
                title=ch["title"],
                footer="THE CLAY DOSSIER",
            )
            ordered_clips.append(_render_card_clip(cp_png, work / f"chapter_{ch_idx}.mp4", chap_dur, w, h))
            chap_cards_inserted += 1
        last_chap = ch_idx
        ordered_clips.append(clip)

    # End card (clean room for YouTube End-Screen cards)
    end_png = _render_card_png(
        work / "end_card.png", w, h,
        kicker=story.get("end_kicker", "CASE FILE CLOSED"),
        title=story.get("end_title", "THE CLAY DOSSIER"),
        footer=story.get("end_footer", "NEW TRUE CASES EVERY WEEK  •  SUBSCRIBE"),
    )
    ordered_clips.append(_render_card_clip(end_png, work / "end_card.mp4", end_dur, w, h))

    concat_txt = work / "concat_long.txt"
    concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in ordered_clips), encoding="utf-8")
    raw_vid = work / "raw_long.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_vid)],
        check=True, timeout=240,
    )

    srt_path = write_srt(timeline, out_dir / "subtitles.srt")
    thumb_path = generate_thumbnail_16_9(hero_keyframe, story["title"], out_dir / "thumbnail_16_9.jpg")

    total_dur = intro_dur + sum(float(e["duration"]) for e in timeline) + (chap_cards_inserted * chap_dur) + end_dur
    final_mp4 = out_dir / "long_16_9.mp4"
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(raw_vid), "-i", str(master_audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart",
            "-t", f"{total_dur:.2f}",
            str(final_mp4),
        ],
        check=True, timeout=240,
    )
    return {"video": final_mp4, "thumbnail": thumb_path, "srt": srt_path}
