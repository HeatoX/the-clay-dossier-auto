"""Handmade 12 FPS stop-motion claymation generator (FLUX.1 + Wan 2.2 ZeroGPU + Practical Light FX)."""
from __future__ import annotations

import logging
import math
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Optional

import numpy as np
from gradio_client import handle_file
from PIL import Image, ImageDraw, ImageEnhance, ImageStat

from . import hf_pool_local, vision_qa

logger = logging.getLogger("CardboardCosmos.ClayMedia")

SPACE_FLUX_DEV = "black-forest-labs/FLUX.1-dev"
SPACE_FLUX_SCHNELL = "black-forest-labs/FLUX.1-schnell"
WAN22_SPACES_POOL = (
    "zerogpu-aoti/wan2-2-fp8da-aoti-faster",
    "r3gm/wan2-2-fp8da-aoti-preview",
    "r3gm/wan2-2-fp8da-aoti-preview2",
)
SPACE_WAN21_FAST = "multimodalart/wan2-1-fast"

RAW_PLASTICINE_PREFIX = "Raw macro studio photo of a gritty handmade physical plasticine clay diorama:"
RAW_CHARACTER_SUFFIX = (
    "rough lumpy matte plasticine clay, heavy visible thumbprints, realistic adult puppet proportions (NOT chibi, NOT child), "
    "tiny matte dark clay eyes with zero gloss and zero eyelashes, corrugated brown cardboard, peeling tape, crinkled dull foil, "
    "harsh bare tungsten lamp, deep shadows, desaturated olive rust palette, 35mm film grain. "
    "STRICTLY physical tabletop clay photo, NOT Pixar, NOT Disney, NOT 3D CGI, NOT cute toy."
)
RAW_PROP_SUFFIX = (
    "rough handmade corrugated brown cardboard, peeling masking tape, crinkled dull kitchen aluminum foil, "
    "matte hand-molded clay textures, harsh single bare tungsten lamp, deep shadows, desaturated olive rust palette, 35mm film grain. "
    "STRICTLY empty still-life tabletop photo with ZERO characters, ZERO dolls, ZERO creatures, ZERO eyes, ZERO hands. "
    "NOT Pixar, NOT Disney, NOT 3D CGI."
)

NEGATIVE_CLAY = (
    "pixar, disney, smooth 3d cgi, blender render, glossy eyes, big cute cartoon eyes, eyelashes, "
    "five detailed fingers, extra fingers, extra hands, warped anatomy, cars, vehicles, duplicate planets, "
    "smooth plastic skin, bright cheerful colors, neon, text errors, watermark, morphing"
)


def _extract_result_path(res) -> Optional[Path]:
    if res is None:
        return None
    if isinstance(res, dict):
        p = res.get("video") or res.get("path") or res.get("url")
        if isinstance(p, dict):
            p = p.get("path") or p.get("url")
        return Path(str(p)) if p and Path(str(p)).is_file() else None
    if isinstance(res, (list, tuple)):
        for item in res:
            found = _extract_result_path(item)
            if found:
                return found
        return None
    cand = Path(str(res))
    return cand if cand.is_file() else None


def _crop_and_save_jpg(raw_path: Path, out_jpg: Path, width: int, height: int) -> bool:
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(raw_path) as im:
        rgb = im.convert("RGB")
        src_r = rgb.width / max(1, rgb.height)
        tgt_r = width / max(1, height)
        if src_r > tgt_r:
            nw = int(round(rgb.height * tgt_r))
            left = (rgb.width - nw) // 2
            rgb = rgb.crop((left, 0, left + nw, rgb.height))
        else:
            nh = int(round(rgb.width / tgt_r))
            top = int(round((rgb.height - nh) * 0.35))
            rgb = rgb.crop((0, top, rgb.width, top + nh))
        rgb = rgb.resize((width, height), Image.Resampling.LANCZOS)
        # Gentle warmth lift if image came out too dark
        luma = float(ImageStat.Stat(rgb.convert("L")).mean[0])
        if luma < 24.0:
            rgb = ImageEnhance.Brightness(rgb).enhance(min(2.0, 42.0 / max(8.0, luma)))
        rgb.save(out_jpg, format="JPEG", quality=93)
    return out_jpg.is_file() and out_jpg.stat().st_size > 15000


def _generate_raw_candidate(full_prompt: str, out_jpg: Path, width: int, height: int, use_seed: int) -> str:
    w_gen, h_gen = (768, 1344) if height > width else (1280, 720)
    w_gen = (w_gen // 16) * 16
    h_gen = (h_gen // 16) * 16

    # Tier 1: FLUX.1-dev (richer raw plasticine thumbprints & corrugated cardboard texture)
    try:
        res, lbl = hf_pool_local.run_zerogpu(
            SPACE_FLUX_DEV,
            lambda cli: cli.predict(
                prompt=full_prompt[:980],
                seed=use_seed,
                randomize_seed=False,
                width=w_gen,
                height=h_gen,
                guidance_scale=3.8,
                num_inference_steps=16,
                api_name="/infer",
            ),
            max_attempts=24,
            on_rotate=lambda m: logger.info("FLUX.1-dev %s", m),
        )
        raw = _extract_result_path(res)
        if raw and _crop_and_save_jpg(raw, out_jpg, width, height):
            return f"FLUX.1-dev ({lbl})"
    except Exception as exc:
        logger.warning("FLUX.1-dev unavailable (%s) -> trying FLUX.1-schnell", str(exc)[:90])

    # Tier 2: FLUX.1-schnell
    try:
        res, lbl = hf_pool_local.run_zerogpu(
            SPACE_FLUX_SCHNELL,
            lambda cli: cli.predict(
                prompt=full_prompt[:980],
                seed=use_seed,
                randomize_seed=False,
                width=w_gen,
                height=h_gen,
                num_inference_steps=4,
                api_name="/infer",
            ),
            max_attempts=24,
            on_rotate=lambda m: logger.info("FLUX.1-schnell %s", m),
        )
        raw = _extract_result_path(res)
        if raw and _crop_and_save_jpg(raw, out_jpg, width, height):
            return f"FLUX.1-schnell ({lbl})"
    except Exception as exc:
        logger.warning("FLUX.1-schnell unavailable (%s) -> trying Pollinations", str(exc)[:90])

    # Tier 3: Pollinations AI
    pw, ph = (576, 1024) if height > width else (1024, 576)
    tmp = out_jpg.with_suffix(".poll.jpg")
    for attempt in range(2):
        cs = (use_seed + attempt * 97) % 2147483647
        url = (
            f"https://image.pollinations.ai/prompt/{urllib.parse.quote(full_prompt[:460])}"
            f"?width={pw}&height={ph}&seed={cs}&nologo=true"
        )
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126.0.0.0 Safari/537.36"},
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = resp.read()
                ctype = (resp.headers.get("Content-Type") or "image").lower()
            if len(data) > 15000 and "image" in ctype:
                tmp.write_bytes(data)
                if _crop_and_save_jpg(tmp, out_jpg, width, height):
                    tmp.unlink(missing_ok=True)
                    return "Pollinations"
        except Exception as exc:
            logger.debug("Pollinations attempt %d failed: %s", attempt + 1, exc)
            time.sleep(1.5)
    tmp.unlink(missing_ok=True)
    raise RuntimeError(f"All image backends failed for keyframe: {out_jpg.name}")


def generate_clay_keyframe(
    prompt: str,
    out_jpg: Path,
    width: int,
    height: int,
    seed: int = 314,
    use_vision_qa: bool = True,
    max_qa_retries: int = 3,
) -> tuple[Path, str]:
    """Generate a raw matte plasticine diorama keyframe gated by Gemini Vision QA (cached on disk)."""
    out_jpg = Path(out_jpg)
    if out_jpg.is_file() and out_jpg.stat().st_size > 15000:
        return out_jpg, "cache"

    # Keep shot description compact so anti-Pixar suffix is NEVER truncated at 980 chars
    core_prompt = prompt.strip()[:390]
    low_core = core_prompt.lower()
    is_prop_only = any(k in low_core for k in ("no people", "completely deserted", "still-life", "cutaway tabletop"))
    suffix = RAW_PROP_SUFFIX if is_prop_only else RAW_CHARACTER_SUFFIX
    extra_fix = ""
    best_motor = "unknown"
    best_score = -1
    best_backup = out_jpg.with_suffix(".best.jpg")

    for attempt in range(max_qa_retries if use_vision_qa else 1):
        use_seed = (int(abs(seed)) + attempt * 1973) % 2147483647
        full_prompt = f"{RAW_PLASTICINE_PREFIX} {core_prompt}.{extra_fix} {suffix}"
        motor = _generate_raw_candidate(full_prompt, out_jpg, width, height, use_seed)
        best_motor = motor

        if not use_vision_qa:
            return out_jpg, motor

        qa = vision_qa.inspect_clay_keyframe(out_jpg, core_prompt)
        if qa.get("skipped"):
            logger.info("VisionQA skipped for %s (%s)", out_jpg.name, qa.get("reason"))
            return out_jpg, motor

        raw_sc = int(qa.get("raw_clay_score", 0))
        anat_sc = int(qa.get("anatomy_logic_score", 0))
        pixar = bool(qa.get("pixar_detected", False))
        issues = str(qa.get("issues", "")).strip()
        combo = (0 if pixar else 20) + raw_sc + anat_sc
        logger.info(
            "  [QA %s try %d/%d] pass=%s raw=%d/10 anat=%d/10 pixar=%s issues=%s",
            out_jpg.name, attempt + 1, max_qa_retries, qa["pass"], raw_sc, anat_sc, pixar, issues[:80],
        )
        if combo > best_score:
            best_score = combo
            shutil.copy2(out_jpg, best_backup)
        if qa["pass"]:
            best_backup.unlink(missing_ok=True)
            return out_jpg, f"{motor} [QA {raw_sc}/{anat_sc}]"

        # Build targeted retry correction
        if pixar:
            extra_fix = (
                " STRICTLY empty gritty cardboard and foil still-life, NO characters, NO creatures."
                if is_prop_only
                else " STRICTLY rough matte adult hand-sculpted plasticine, zero smooth CGI, zero chibi, zero Pixar."
            )
        else:
            extra_fix = (
                " STRICTLY empty inanimate objects only, NO dolls, NO eyes, NO hands."
                if is_prop_only
                else " STRICTLY clean realistic adult plasticine puppet, no extra limbs or weird objects."
            )
        out_jpg.unlink(missing_ok=True)

    # Restore highest-scoring candidate if all attempts had minor warnings
    if best_backup.is_file():
        best_backup.replace(out_jpg)
    return out_jpg, f"{best_motor} [QA-best]"


# ---------------------------------------------------------------------------
# Practical miniature lighting curves (vectorized numpy)
# ---------------------------------------------------------------------------

def _apply_light_fx(frame_rgb: np.ndarray, u: float, t: float, light_fx: str) -> np.ndarray:
    """Apply physical miniature lighting effects driven by story progress u in [0, 1]."""
    if not light_fx or light_fx == "none":
        return frame_rgb

    arr = frame_rgb.astype(np.float32)
    h, w, _ = arr.shape

    if light_fx == "blackout_cascade":
        # Smooth organic dimming of warm tungsten windows & reflections (soft feather -> zero dark halos)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        warm_raw = np.clip((r - b - 10.0) / 140.0, 0.0, 1.0) * np.clip((r - 55.0) / 160.0, 0.0, 1.0)
        xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        wave = np.clip((u - (0.10 + xs * 0.44)) / 0.28, 0.0, 1.0)
        dim_w = 1.0 - 0.72 * warm_raw * wave
        dim_g = 1.0 - 0.68 * warm_raw * wave
        ambient = 1.0 - 0.56 * np.clip((u - 0.06) / 0.66, 0.0, 1.0)
        arr[:, :, 0] *= dim_w * ambient
        arr[:, :, 1] *= dim_g * ambient
        arr[:, :, 2] *= (1.0 - 0.22 * warm_raw * wave) * (ambient + 0.09 * np.clip((u - 0.15) / 0.65, 0.0, 1.0))
        return np.clip(arr, 0, 255).astype(np.uint8)

    if light_fx == "lights_restore":
        # Starts in cool moonlit blackout, then warm miniature windows & reflections bloom softly back ON
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        warm_raw = np.clip((r - b - 8.0) / 145.0, 0.0, 1.0) * np.clip((r - 45.0) / 170.0, 0.0, 1.0)
        xs = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        on_wave = np.clip((u - (0.06 + xs * 0.34)) / 0.30, 0.0, 1.0)
        smooth_on = on_wave * on_wave * (3.0 - 2.0 * on_wave)
        flicker = 1.0 + 0.08 * math.sin(t * 18.0) * float(0.2 < u < 0.75)
        ambient = 0.28 + 0.76 * np.clip((u - 0.04) / 0.68, 0.0, 1.0)
        warm_gain = 0.36 + 0.70 * smooth_on * flicker
        arr[:, :, 0] *= ambient * ((1.0 - warm_raw) + warm_raw * warm_gain)
        arr[:, :, 1] *= ambient * ((1.0 - warm_raw) + warm_raw * (0.40 + 0.64 * smooth_on * flicker))
        arr[:, :, 2] *= (ambient + 0.08 * (1.0 - smooth_on)) * ((1.0 - warm_raw) + warm_raw * (0.62 + 0.38 * smooth_on))
        return np.clip(arr, 0, 255).astype(np.uint8)

    if light_fx == "red_alarm_pulse":
        pulse = 0.5 + 0.5 * math.sin(t * math.tau * 0.95)
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        dist2 = ((xx - 0.72) / 0.55) ** 2 + ((yy - 0.66) / 0.45) ** 2
        glow = np.exp(-dist2 * 1.45) * (0.12 + 0.28 * (pulse ** 2))
        arr[:, :, 0] += glow * 215.0
        arr[:, :, 1] += glow * 18.0
        arr[:, :, 2] += glow * 24.0
        return np.clip(arr, 0, 255).astype(np.uint8)

    if light_fx == "aurora_shimmer":
        yy = np.linspace(0.0, 1.0, h, dtype=np.float32)[:, None]
        xx = np.linspace(0.0, 1.0, w, dtype=np.float32)[None, :]
        band = np.exp(-((yy - (0.28 + 0.06 * np.sin(xx * 5.0 + t * 0.9))) / 0.17) ** 2)
        ribbon = 0.55 + 0.45 * np.sin(xx * 10.0 - t * 1.25 + np.sin(yy * 6.0) * 1.5)
        shimmer = band * ribbon * 0.22
        arr[:, :, 0] += shimmer * 32.0
        arr[:, :, 1] += shimmer * 215.0
        arr[:, :, 2] += shimmer * 155.0
        return np.clip(arr, 0, 255).astype(np.uint8)

    if light_fx == "warm_flicker":
        breath = 1.0 + 0.045 * math.sin(t * 3.8) + 0.02 * math.sin(t * 9.3)
        arr[:, :, 0] *= breath * 1.01
        arr[:, :, 1] *= breath
        arr[:, :, 2] *= 1.0 + 0.015 * math.sin(t * 3.8)
        return np.clip(arr, 0, 255).astype(np.uint8)

    return frame_rgb


def _video_duration(path: Path) -> float:
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
            capture_output=True, text=True, timeout=15,
        )
        return max(0.1, float((r.stdout or "0").strip()))
    except Exception:
        return 0.0


def _finalize_12fps_from_video(
    raw_mp4: Path,
    out_mp4: Path,
    target_dur: float,
    width: int,
    height: int,
    light_fx: str = "none",
) -> None:
    """Convert raw video into authentic 12 FPS stop-motion (on twos at 24 FPS) + subtle grain + optional light_fx."""
    target_dur = max(1.0, float(target_dur))
    rdur = _video_duration(raw_mp4)
    if rdur <= 0.3:
        raise RuntimeError("Invalid raw video clip")
    n_unique = max(12, int(round(target_dur * 12.0)))
    tmp = out_mp4.with_suffix(".fin.mp4")

    if not light_fx or light_fx == "none":
        base_vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
        stretch = ""
        if rdur < target_dur - 0.08:
            ratio = target_dur / rdur
            if ratio <= 1.85:
                stretch = f"setpts={ratio * 1.03:.4f}*PTS,"
            else:
                stretch = "setpts=1.55*PTS,"
        stream_opt = ["-stream_loop", "-1"] if (rdur * 1.55 < target_dur) else []
        vf = f"{stretch}{base_vf},fps=12,fps=24,noise=alls=3:allf=t,eq=contrast=1.06:saturation=1.08,format=yuv420p"
        subprocess.run(
            [
                "ffmpeg", "-y", "-loglevel", "error", *stream_opt, "-i", str(raw_mp4),
                "-vf", vf, "-t", f"{target_dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-an",
                str(tmp),
            ],
            check=True, timeout=120,
        )
        tmp.replace(out_mp4)
        return

    # Frame-accurate light_fx pass at 12 FPS, duplicating each frame (on twos -> 24 FPS stream)
    pre_mp4 = out_mp4.with_suffix(".pre.mp4")
    base_vf = f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}"
    stretch = ""
    if rdur < target_dur - 0.08:
        ratio = target_dur / rdur
        stretch = f"setpts={min(1.8, ratio * 1.03):.4f}*PTS,"
    stream_opt = ["-stream_loop", "-1"] if (rdur * 1.8 < target_dur) else []
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", *stream_opt, "-i", str(raw_mp4),
            "-vf", f"{stretch}{base_vf},fps=12,format=rgb24",
            "-frames:v", str(n_unique), "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "12",
            str(pre_mp4),
        ],
        check=True, timeout=120,
    )
    dec = subprocess.Popen(
        [
            "ffmpeg", "-loglevel", "error", "-i", str(pre_mp4),
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-",
        ],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    enc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", "24",
            "-i", "-", "-vf", "noise=alls=3:allf=t,eq=contrast=1.06:saturation=1.08,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-an",
            str(tmp),
        ],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    frame_bytes = width * height * 3
    try:
        last_buf: Optional[bytes] = None
        for idx in range(n_unique):
            raw = dec.stdout.read(frame_bytes) if dec.stdout else b""
            if len(raw) == frame_bytes:
                arr = np.frombuffer(raw, dtype=np.uint8).reshape((height, width, 3))
                u = idx / max(1.0, float(n_unique - 1))
                t = idx / 12.0
                fx_arr = _apply_light_fx(arr, u, t, light_fx)
                last_buf = fx_arr.tobytes()
            if last_buf is None:
                break
            # Write twice -> authentic 12 FPS animated on twos inside 24 FPS container
            enc.stdin.write(last_buf)
            enc.stdin.write(last_buf)
        enc.stdin.close()
        dec.wait(timeout=30)
        enc.wait(timeout=120)
    finally:
        for p in (dec, enc):
            if p.poll() is None:
                p.kill()
    pre_mp4.unlink(missing_ok=True)
    if tmp.is_file() and tmp.stat().st_size > 15000:
        tmp.replace(out_mp4)
    else:
        raise RuntimeError(f"Failed light_fx finalization for {out_mp4.name}")


def animate_clay_diorama_12fps(
    kf_path: Path,
    out_mp4: Path,
    target_dur: float,
    width: int,
    height: int,
    cam_mode: str = "push_in",
    light_fx: str = "none",
    seed: int = 0,
) -> Path:
    """Authentic stepped 12 FPS stop-motion diorama camera rig with micro-jitter, dust motes & light_fx."""
    target_dur = max(1.0, float(target_dur))
    n_unique = max(12, int(round(target_dur * 12.0)))
    tmp = out_mp4.with_suffix(".dio.mp4")

    base_im = Image.open(kf_path).convert("RGB")
    bw, bh = int(width * 1.18), int(height * 1.18)
    master = base_im.resize((bw, bh), Image.Resampling.LANCZOS)

    rng = np.random.default_rng(abs(int(seed)) + 17)
    motes = [
        {
            "x": float(rng.uniform(0.05, 0.95)),
            "y": float(rng.uniform(0.08, 0.92)),
            "vx": float(rng.uniform(-0.012, 0.012)),
            "vy": float(rng.uniform(-0.022, -0.006)),
            "r": int(rng.integers(2, 5)),
            "ph": float(rng.uniform(0.0, math.tau)),
        }
        for _ in range(16)
    ]

    enc = subprocess.Popen(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", "24",
            "-i", "-", "-vf", "noise=alls=3:allf=t,eq=contrast=1.06:saturation=1.07,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-an",
            str(tmp),
        ],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        for i in range(n_unique):
            u = i / max(1.0, float(n_unique - 1))
            t = i / 12.0
            # Ease in-out curve for physical camera dolly feel
            eu = u * u * (3.0 - 2.0 * u)
            if cam_mode == "pull_out":
                zoom = 1.14 - 0.10 * eu
                px, py = 0.5, 0.5
            elif cam_mode == "pan_right":
                zoom = 1.11
                px, py = 0.18 + 0.64 * eu, 0.5
            elif cam_mode == "pan_left":
                zoom = 1.11
                px, py = 0.82 - 0.64 * eu, 0.5
            elif cam_mode == "tilt_up":
                zoom = 1.12
                px, py = 0.5, 0.78 - 0.56 * eu
            else:  # push_in
                zoom = 1.02 + 0.11 * eu
                px, py = 0.5, 0.48

            cw = max(320, min(bw - 4, int(round(width / zoom))))
            ch = max(180, min(bh - 4, int(round(height / zoom))))
            # Subtle 1px stop-motion hand-rigged micro-jitter
            jx = int(rng.choice([-1, 0, 0, 0, 1]))
            jy = int(rng.choice([-1, 0, 0, 0, 1]))
            x0 = int(max(0, min(bw - cw, (bw - cw) * px + jx)))
            y0 = int(max(0, min(bh - ch, (bh - ch) * py + jy)))

            crop = master.crop((x0, y0, x0 + cw, y0 + ch)).resize((width, height), Image.Resampling.BILINEAR)
            ov = Image.new("RGBA", (width, height), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            for m in motes:
                mx = ((m["x"] + m["vx"] * t) % 1.0) * width
                my = ((m["y"] + m["vy"] * t) % 1.0) * height
                alpha = int(38 + 34 * math.sin(t * 2.4 + m["ph"]))
                r = m["r"]
                d.ellipse((mx - r, my - r, mx + r, my + r), fill=(255, 240, 200, alpha))
            comp = Image.alpha_composite(crop.convert("RGBA"), ov).convert("RGB")
            arr = np.array(comp, dtype=np.uint8)
            arr = _apply_light_fx(arr, u, t, light_fx)
            raw = arr.tobytes()
            # On twos (12 FPS animated inside 24 FPS stream)
            enc.stdin.write(raw)
            enc.stdin.write(raw)
        enc.stdin.close()
        enc.wait(timeout=120)
    finally:
        if enc.poll() is None:
            enc.kill()
    if not tmp.is_file() or tmp.stat().st_size < 15000:
        raise RuntimeError(f"Diorama render failed for {out_mp4.name}")
    tmp.replace(out_mp4)
    return out_mp4


def animate_clay_wan22(
    kf_path: Path,
    motion_prompt: str,
    out_mp4: Path,
    target_dur: float,
    width: int,
    height: int,
    seed: int = 314,
    space_offset: int = 0,
    light_fx: str = "none",
    cam_mode: str = "push_in",
) -> tuple[Path, str]:
    """Animate a claymation keyframe via Wan 2.2 ZeroGPU -> Wan 2.1 Fast -> 12 FPS Diorama fallback."""
    out_mp4 = Path(out_mp4)
    raw_cache = out_mp4.with_suffix(".ia_raw.mp4")
    motor_cache = out_mp4.with_suffix(".ia_motor.txt")

    if raw_cache.is_file() and raw_cache.stat().st_size > 15000:
        _finalize_12fps_from_video(raw_cache, out_mp4, target_dur, width, height, light_fx=light_fx)
        lbl = motor_cache.read_text(encoding="utf-8").strip() if motor_cache.is_file() else "Wan 2.2"
        return out_mp4, f"{lbl} (cache)"

    full_motion = (
        f"{motion_prompt.strip()}, very subtle authentic stop-motion plasticine animation, minimal steady movement, "
        f"zero morphing, zero new objects, physical tabletop clay set, harsh tungsten shadow"
    )[:680]
    dur_wan = round(max(3.0, min(3.8, float(target_dur))), 1)
    use_seed = int(abs(seed)) % 2147483647

    n_sp = len(WAN22_SPACES_POOL)
    ordered = [WAN22_SPACES_POOL[(space_offset + k) % n_sp] for k in range(n_sp)]
    for sp_id in ordered:
        try:
            def _call(cli, _sp=sp_id):
                if _sp.startswith("r3gm/"):
                    return cli.predict(
                        input_image=handle_file(str(kf_path)),
                        last_image=None,
                        prompt=full_motion,
                        steps=5,
                        negative_prompt=NEGATIVE_CLAY,
                        duration_seconds=dur_wan,
                        guidance_scale=1.0,
                        guidance_scale_2=1.0,
                        seed=use_seed,
                        randomize_seed=False,
                        api_name="/generate_video",
                    )
                return cli.predict(
                    input_image=handle_file(str(kf_path)),
                    prompt=full_motion,
                    steps=5,
                    negative_prompt=NEGATIVE_CLAY,
                    duration_seconds=dur_wan,
                    guidance_scale=1.0,
                    guidance_scale_2=1.0,
                    seed=use_seed,
                    randomize_seed=False,
                    api_name="/generate_video",
                )

            res, tok_lbl = hf_pool_local.run_zerogpu(
                sp_id,
                _call,
                max_attempts=12,
                on_rotate=lambda m, _sp=sp_id: logger.info("%s %s", _sp.split("/")[-1], m),
            )
            raw = _extract_result_path(res)
            if raw and raw.stat().st_size > 15000:
                shutil.copy2(raw, raw_cache)
                lbl = f"Wan 2.2 ({sp_id.split('/')[-1]} · {tok_lbl})"
                motor_cache.write_text(lbl, encoding="utf-8")
                _finalize_12fps_from_video(raw_cache, out_mp4, target_dur, width, height, light_fx=light_fx)
                return out_mp4, lbl
        except Exception as exc:
            logger.warning("Wan 2.2 %s skipped (%s)", sp_id, str(exc)[:80])

    # Fallback: Wan 2.1 Fast
    try:
        wh = (512, 896) if height > width else (896, 512)
        res, tok_lbl = hf_pool_local.run_zerogpu(
            SPACE_WAN21_FAST,
            lambda cli: cli.predict(
                input_image=handle_file(str(kf_path)),
                prompt=full_motion,
                height=wh[1],
                width=wh[0],
                negative_prompt=NEGATIVE_CLAY,
                duration_seconds=dur_wan,
                guidance_scale=1.0,
                steps=4,
                seed=use_seed,
                randomize_seed=False,
                api_name="/generate_video",
            ),
            max_attempts=5,
        )
        raw = _extract_result_path(res)
        if raw and raw.stat().st_size > 15000:
            shutil.copy2(raw, raw_cache)
            lbl = f"Wan 2.1 Fast ({tok_lbl})"
            motor_cache.write_text(lbl, encoding="utf-8")
            _finalize_12fps_from_video(raw_cache, out_mp4, target_dur, width, height, light_fx=light_fx)
            return out_mp4, lbl
    except Exception as exc:
        logger.warning("Wan 2.1 Fast skipped (%s)", str(exc)[:80])

    # Final fallback: authentic 12 FPS stop-motion diorama camera rig with light_fx
    animate_clay_diorama_12fps(
        kf_path, out_mp4, target_dur, width, height,
        cam_mode=cam_mode, light_fx=light_fx, seed=use_seed,
    )
    return out_mp4, "Diorama 12fps"
