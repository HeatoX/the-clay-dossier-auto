"""Cardboard Cosmos — Preview Producer for Short (9:16) and Long Anthology (16:9).

Runs parallel ZeroGPU keyframe + Wan 2.2 generation with full disk caching,
exact audio-locked scene timing, procedural cosmic score + SFX, and clean local output.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import logging
import time
from pathlib import Path
from typing import Dict, List, Tuple

from engine import audio_synth, clay_media, hf_pool_local, stories_catalog, video_assembler

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", datefmt="%H:%M:%S")
logger = logging.getLogger("CardboardCosmos")

ROOT = Path(__file__).resolve().parent


def _produce_story(story: dict, out_dir: Path, width: int, height: int, is_short: bool) -> dict:
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)
    kf_dir = out_dir / "_keyframes"
    clip_dir = out_dir / "_clips"
    kf_dir.mkdir(parents=True, exist_ok=True)
    clip_dir.mkdir(parents=True, exist_ok=True)

    segments = story["segments"]
    intro_dur = 0.0 if is_short else float(story.get("intro_card_dur", 4.5))
    end_dur = 2.4 if is_short else float(story.get("end_card_dur", 5.0))
    chap_dur = 0.0 if is_short else float(story.get("chapter_card_dur", 3.5))

    logger.info("Using %d HuggingFace ZeroGPU tokens from pool.", hf_pool_local.token_count())

    # 1. Narration TTS first -> exact millisecond timeline for zero sync drift!
    logger.info("Synthesizing %d narration segments (%s)...", len(segments), story.get("voice"))
    narr_wav, timeline, narr_dur = audio_synth.synthesize_segments(
        segments,
        out_dir=out_dir,
        voice=story.get("voice", "en-US-BrianMultilingualNeural"),
        rate=story.get("rate", "-6%"),
        pitch=story.get("pitch", "+0Hz"),
        lead_in_sec=intro_dur,
    )
    total_video_dur = narr_dur + end_dur
    logger.info("Narration ready: %.1fs (total video target: %.1fs = %.2f min)", narr_dur, total_video_dur, total_video_dur / 60.0)

    # 2. Original procedural electric-piano cosmic score + timed diegetic SFX
    sfx_cues: List[Tuple[float, str]] = []
    last_chap = None
    for entry in timeline:
        if entry.get("sfx"):
            sfx_cues.append((float(entry["start"]) + float(entry.get("sfx_offset", 0.15)), entry["sfx"]))
        ch = entry.get("chapter")
        if ch is not None and last_chap is not None and ch != last_chap and chap_dur > 0:
            # Chime cleanly inside chapter card gap right before the new chapter narration
            sfx_cues.append((max(0.0, float(entry["start"]) - chap_dur * 0.78), "chapter_chime"))
        last_chap = ch

    score_wav = out_dir / "score_sfx.wav"
    master_wav = out_dir / "audio_master.wav"
    logger.info("Composing copyright-free cosmic score + %d diegetic SFX cues...", len(sfx_cues))
    audio_synth.build_cinematic_score(total_video_dur, sfx_cues, score_wav, mood=story.get("mood", "cosmic"))
    audio_synth.mix_master_audio(narr_wav, score_wav, master_wav)

    # 3. Generate keyframes in parallel (3 workers)
    logger.info("Generating %d claymation keyframes (%dx%d)...", len(segments), width, height)
    kf_paths: Dict[int, Path] = {}
    kf_motors: Dict[int, str] = {}

    def _gen_kf(idx_seg):
        idx, seg = idx_seg
        out_p = kf_dir / f"{seg['id']}.jpg"
        p, motor = clay_media.generate_clay_keyframe(
            seg["prompt"], out_p, width, height, seed=4100 + idx * 137 + (0 if is_short else 900)
        )
        return idx, p, motor

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        for idx, p, motor in ex.map(_gen_kf, enumerate(segments)):
            kf_paths[idx] = p
            kf_motors[idx] = motor
            logger.info("  [KF %02d/%02d] %s -> %s", idx + 1, len(segments), segments[idx]["id"], motor)

    # 4. Animate each shot (Wan 2.2 ZeroGPU for hero/short shots, 12 FPS diorama rig for supporting long shots)
    logger.info("Animating %d shots at 12 FPS stop-motion cadence...", len(segments))
    scene_clips: List[Path] = [Path("")] * len(segments)
    anim_motors: Dict[int, str] = {}

    def _anim(idx_seg):
        idx, seg = idx_seg
        entry = timeline[idx]
        target_dur = float(entry["duration"])
        kf = kf_paths[idx]
        out_mp4 = clip_dir / f"{seg['id']}.mp4"
        if seg.get("animate") == "wan22":
            p, motor = clay_media.animate_clay_wan22(
                kf, seg.get("motion_prompt", "subtle gentle claymation breathing and lighting motion"),
                out_mp4, target_dur, width, height,
                seed=8200 + idx * 71, space_offset=idx,
                light_fx=seg.get("light_fx", "none"), cam_mode=seg.get("cam_mode", "push_in"),
            )
            return idx, p, motor
        p = clay_media.animate_clay_diorama_12fps(
            kf, out_mp4, target_dur, width, height,
            cam_mode=seg.get("cam_mode", "push_in"),
            light_fx=seg.get("light_fx", "none"),
            seed=9300 + idx * 41,
        )
        return idx, p, f"Diorama 12fps ({seg.get('light_fx', 'none')})"

    # Wan 2.2 shots run with max_workers=2 to avoid piling onto ZeroGPU queues; diorama shots are fast CPU
    wan_items = [(i, s) for i, s in enumerate(segments) if s.get("animate") == "wan22"]
    dio_items = [(i, s) for i, s in enumerate(segments) if s.get("animate") != "wan22"]

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex_wan:
        for idx, p, motor in ex_wan.map(_anim, wan_items):
            scene_clips[idx] = p
            anim_motors[idx] = motor
            logger.info("  [ANIM %02d/%02d] %s -> %s (%.1fs)", idx + 1, len(segments), segments[idx]["id"], motor, timeline[idx]["duration"])

    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex_dio:
        for idx, p, motor in ex_dio.map(_anim, dio_items):
            scene_clips[idx] = p
            anim_motors[idx] = motor
            logger.info("  [ANIM %02d/%02d] %s -> %s (%.1fs)", idx + 1, len(segments), segments[idx]["id"], motor, timeline[idx]["duration"])

    # 5. Final assembly
    if is_short:
        final_mp4 = video_assembler.assemble_short(out_dir, story, scene_clips, master_wav, timeline, end_card_dur=end_dur)
        result = {"video": str(final_mp4)}
    else:
        hero_kf = kf_paths.get(0) or next(iter(kf_paths.values()))
        # Prefer Chapter III wide aurora/town or Chapter I lighthouse hero frame
        if 0 in kf_paths:
            hero_kf = kf_paths[0]
        res = video_assembler.assemble_long(out_dir, story, scene_clips, master_wav, timeline, hero_keyframe=hero_kf)
        result = {k: str(v) for k, v in res.items()}

    report = {
        "title": story["title"],
        "mode": "short" if is_short else "long",
        "elapsed_sec": round(time.time() - t0, 1),
        "total_duration_sec": round(total_video_dur, 2),
        "outputs": result,
        "keyframe_motors": kf_motors,
        "anim_motors": anim_motors,
    }
    (out_dir / "build_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    logger.info("DONE [%s] in %.1fs -> %s", story["title"], time.time() - t0, result["video"])
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description="Cardboard Cosmos Preview Producer")
    parser.add_argument("--mode", choices=["short", "short_v2", "short_v3", "alcatraz", "long", "both"], default="both")
    args = parser.parse_args()

    if args.mode in ("short", "both"):
        _produce_story(
            stories_catalog.SHORT_SIGNAL_ZERO,
            ROOT / "output" / "PREVIEW_SHORT_Signal_Zero",
            width=1080, height=1920, is_short=True,
        )
    if args.mode == "short_v2":
        _produce_story(
            stories_catalog.SHORT_V2_CARDBOARD_WINDOW,
            ROOT / "output" / "PREVIEW_SHORT_V2_Cardboard_Window",
            width=1080, height=1920, is_short=True,
        )
    if args.mode == "short_v3":
        from engine import v3_pipeline
        v3_pipeline.produce_v3_short(
            stories_catalog.SHORT_V3_LAST_HUMAN_HOUR1,
            ROOT / "output" / "PREVIEW_SHORT_V3_Last_Human_Hour1",
        )
    if args.mode == "alcatraz":
        from engine import v3_pipeline
        v3_pipeline.produce_v3_short(
            stories_catalog.SHORT_V4_ALCATRAZ_1962,
            ROOT / "output" / "PREVIEW_ALCATRAZ_1962",
        )
    if args.mode in ("long", "both"):
        _produce_story(
            stories_catalog.LONG_THREE_SIGNALS,
            ROOT / "output" / "PREVIEW_LONG_Three_Signals",
            width=1920, height=1080, is_short=False,
        )


if __name__ == "__main__":
    main()
