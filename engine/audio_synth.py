"""Broadcast-grade narration, original procedural cosmic score, and diegetic SFX mixer ($0)."""
from __future__ import annotations

import asyncio
import json
import math
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import wave

SAMPLE_RATE = 48000


def _ffprobe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, timeout=20,
    )
    return max(0.05, float((r.stdout or "0").strip()))


async def _tts_to_mp3(text: str, out_mp3: Path, voice: str, rate: str, pitch: str) -> None:
    import edge_tts
    comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
    await comm.save(str(out_mp3))


def _make_silence_wav(duration: float, out_wav: Path) -> None:
    n = max(1, int(round(max(0.0, duration) * SAMPLE_RATE)))
    zeros = np.zeros((n, 2), dtype=np.int16)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(zeros.tobytes())


def synthesize_segments(
    segments: List[Dict[str, Any]],
    out_dir: Path,
    voice: str = "en-US-BrianMultilingualNeural",
    rate: str = "-6%",
    pitch: str = "+0Hz",
    lead_in_sec: float = 0.0,
) -> Tuple[Path, List[Dict[str, Any]], float]:
    """Synthesize each scene narration to exact 48kHz stereo WAVs with zero sync drift.

    Each segment may specify:
      - id, text, pause_before (float), pause_after (float), insert_gap_before (float, e.g. chapter card)
    Returns (polished_narration_wav, timeline_entries, total_duration_sec).
    """
    out_dir = Path(out_dir)
    audio_dir = out_dir / "_audio_segs"
    audio_dir.mkdir(parents=True, exist_ok=True)

    timeline: List[Dict[str, Any]] = []
    concat_parts: List[Path] = []
    cursor = 0.0

    if lead_in_sec > 0.02:
        lead_wav = audio_dir / "lead_in.wav"
        _make_silence_wav(lead_in_sec, lead_wav)
        concat_parts.append(lead_wav)
        cursor += lead_in_sec

    for idx, seg in enumerate(segments):
        sid = seg.get("id", f"s{idx+1:02d}")
        text = (seg.get("text") or "").strip()
        gap_before = float(seg.get("insert_gap_before", 0.0))
        if gap_before > 0.02:
            gw = audio_dir / f"{sid}_gap.wav"
            _make_silence_wav(gap_before, gw)
            concat_parts.append(gw)
            cursor += gap_before

        pause_before = float(seg.get("pause_before", 0.15))
        pause_after = float(seg.get("pause_after", 0.45))

        raw_mp3 = audio_dir / f"{sid}.mp3"
        seg_wav = audio_dir / f"{sid}.wav"
        if not seg_wav.is_file() or seg_wav.stat().st_size < 4000:
            last_exc: Optional[Exception] = None
            candidates = [
                (voice, rate, pitch),
                (voice, "+0%", "+0Hz"),
                ("en-US-ChristopherNeural", "-6%", "-2Hz"),
                ("en-US-GuyNeural", "-6%", "-2Hz"),
            ]
            for v_try, r_try, p_try in candidates:
                try:
                    asyncio.run(_tts_to_mp3(text, raw_mp3, v_try, r_try, p_try))
                    if raw_mp3.is_file() and raw_mp3.stat().st_size > 1000:
                        break
                except Exception as exc:
                    last_exc = exc
            if not raw_mp3.is_file() or raw_mp3.stat().st_size <= 1000:
                raise RuntimeError(f"edge-tts failed for segment {sid}: {last_exc}")
            subprocess.run(
                [
                    "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_mp3),
                    "-af", "silenceremove=start_periods=1:start_silence=0.04:start_threshold=-46dB,areverse,silenceremove=start_periods=1:start_silence=0.06:start_threshold=-46dB,areverse",
                    "-ar", str(SAMPLE_RATE), "-ac", "2", "-sample_fmt", "s16", str(seg_wav),
                ],
                check=True, timeout=30,
            )

        speech_dur = _ffprobe_duration(seg_wav)
        pre_wav = audio_dir / f"{sid}_pre.wav"
        post_wav = audio_dir / f"{sid}_post.wav"
        _make_silence_wav(pause_before, pre_wav)
        _make_silence_wav(pause_after, post_wav)

        seg_start = cursor
        speech_start = seg_start + pause_before
        speech_end = speech_start + speech_dur
        seg_end = speech_end + pause_after
        cursor = seg_end

        if pause_before > 0.01:
            concat_parts.append(pre_wav)
        concat_parts.append(seg_wav)
        if pause_after > 0.01:
            concat_parts.append(post_wav)

        timeline.append({
            "id": sid,
            "chapter": seg.get("chapter"),
            "text": text,
            "start": round(seg_start, 3),
            "speech_start": round(speech_start, 3),
            "speech_end": round(speech_end, 3),
            "end": round(seg_end, 3),
            "duration": round(seg_end - seg_start, 3),
            "speech_duration": round(speech_dur, 3),
            "sfx": seg.get("sfx"),
            "sfx_offset": float(seg.get("sfx_offset", 0.15)),
            "light_fx": seg.get("light_fx", "none"),
            "cam_mode": seg.get("cam_mode", "push_in"),
            "animate": seg.get("animate", "diorama"),
        })

    concat_list = audio_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in concat_parts), encoding="utf-8")
    raw_narr = out_dir / "narration_raw.wav"
    polished_narr = out_dir / "narration_master.wav"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_narr)],
        check=True, timeout=60,
    )
    # Warm intimate storytelling vocal chain
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(raw_narr),
            "-af", "highpass=f=68,lowshelf=g=2.5:f=175,equalizer=f=3200:t=q:w=1.2:g=1.4,acompressor=threshold=-20dB:ratio=2.4:attack=18:release=190:makeup=2.2",
            "-ar", str(SAMPLE_RATE), "-ac", "2", str(polished_narr),
        ],
        check=True, timeout=60,
    )
    total_dur = _ffprobe_duration(polished_narr)
    (out_dir / "timeline.json").write_text(json.dumps(timeline, indent=2), encoding="utf-8")
    return polished_narr, timeline, total_dur


# ---------------------------------------------------------------------------
# Original Copyright-Free Cosmic Electric-Piano Score & Diegetic SFX (numpy)
# ---------------------------------------------------------------------------

def _mix_stereo(buf: np.ndarray, start_s: float, wave_mono: np.ndarray, pan: float = 0.0, gain: float = 1.0) -> None:
    i0 = int(round(start_s * SAMPLE_RATE))
    if i0 >= len(buf) or len(wave_mono) == 0:
        return
    if i0 < 0:
        wave_mono = wave_mono[-i0:]
        i0 = 0
    n = min(len(wave_mono), len(buf) - i0)
    if n <= 0:
        return
    angle = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi / 4.0)
    gl = math.cos(angle) * gain
    gr = math.sin(angle) * gain
    seg = wave_mono[:n]
    buf[i0:i0 + n, 0] += seg * gl
    buf[i0:i0 + n, 1] += seg * gr


def _epiano_note(freq: float, dur: float, amp: float = 0.25) -> np.ndarray:
    t = np.arange(int(dur * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    attack = np.minimum(1.0, t / 0.018)
    decay = np.exp(-t * 1.15)
    body = (
        np.sin(2.0 * math.pi * freq * t)
        + 0.34 * np.sin(2.0 * math.pi * (freq * 2.0) * t) * np.exp(-t * 2.6)
        + 0.14 * np.sin(2.0 * math.pi * (freq * 3.0) * t) * np.exp(-t * 4.5)
        + 0.06 * np.sin(2.0 * math.pi * (freq * 4.003) * t) * np.exp(-t * 6.5)
    )
    trem = 0.92 + 0.08 * np.sin(2.0 * math.pi * 2.7 * t)
    return (body * attack * decay * trem * amp).astype(np.float32)


def _pad_chord(freqs: List[float], dur: float, amp: float = 0.11) -> np.ndarray:
    t = np.arange(int(dur * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
    fade_in = np.minimum(1.0, t / min(1.8, dur * 0.28))
    fade_out = np.minimum(1.0, np.maximum(0.0, (dur - t) / min(2.2, dur * 0.30)))
    env = fade_in * fade_out
    sig = np.zeros_like(t)
    for idx, f in enumerate(freqs):
        det = 1.0 + (0.0022 if idx % 2 == 0 else -0.0022)
        sig += 0.55 * np.sin(2.0 * math.pi * f * t)
        sig += 0.30 * np.sin(2.0 * math.pi * f * det * t)
        sig += 0.15 * np.sin(2.0 * math.pi * (f * 2.0) * t)
    sig /= max(1.0, len(freqs))
    return (sig * env * amp).astype(np.float32)


def _render_sfx(name: str) -> Tuple[np.ndarray, float]:
    """Return (mono_float32_wave, gain) for a tactile stop-motion diegetic sound effect."""
    rng = np.random.default_rng(abs(hash(name)) % 99991)
    if name == "alarm_pulse":
        t = np.arange(int(2.6 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        sig = np.zeros_like(t)
        for st in (0.0, 0.85, 1.70):
            mask = (t >= st) & (t < st + 0.36)
            lt = t[mask] - st
            env = np.minimum(1.0, lt / 0.02) * np.exp(-lt * 6.5)
            sig[mask] += (np.sin(2 * math.pi * 660 * lt) + 0.28 * np.sin(2 * math.pi * 990 * lt)) * env
        return sig * 0.22, 0.65
    if name == "lever_clunk":
        t = np.arange(int(0.65 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        thump = np.sin(2 * math.pi * (145 * np.exp(-t * 14) + 46) * t) * np.exp(-t * 18)
        click_noise = rng.normal(0, 1, len(t)).astype(np.float32) * np.exp(-np.abs(t - 0.055) * 160)
        latch = np.sin(2 * math.pi * 920 * np.maximum(0.0, t - 0.12)) * np.exp(-np.maximum(0.0, t - 0.12) * 55) * (t >= 0.12)
        return (thump * 0.72 + click_noise * 0.22 + latch * 0.22).astype(np.float32), 0.90
    if name == "power_down":
        t = np.arange(int(2.6 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        freq = 240.0 * np.exp(-t * 1.15) + 32.0
        phase = 2.0 * math.pi * np.cumsum(freq) / SAMPLE_RATE
        env = np.minimum(1.0, t / 0.08) * np.exp(-t * 1.25)
        hum = (np.sin(phase) + 0.35 * np.sin(phase * 2.0)) * env
        sub_drop = np.sin(2 * math.pi * 52 * t) * np.exp(-t * 2.1) * 0.4
        return (hum * 0.35 + sub_drop * 0.35).astype(np.float32), 0.80
    if name == "lights_restore":
        t = np.arange(int(2.8 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        sig = np.zeros_like(t)
        for idx, f in enumerate((261.63, 329.63, 392.00, 523.25, 659.25)):
            st = idx * 0.16
            m = t >= st
            lt = t[m] - st
            sig[m] += np.sin(2 * math.pi * f * lt) * np.minimum(1.0, lt / 0.05) * np.exp(-lt * 1.45) * 0.22
        return sig.astype(np.float32), 0.75
    if name == "lighthouse_beam":
        t = np.arange(int(3.6 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        env = np.minimum(1.0, t / 0.9) * np.exp(-np.maximum(0.0, t - 1.1) * 1.2)
        horn = (np.sin(2 * math.pi * 87.31 * t) + 0.45 * np.sin(2 * math.pi * 130.81 * t) + 0.2 * np.sin(2 * math.pi * 174.61 * t)) * env
        return (horn * 0.26).astype(np.float32), 0.70
    if name == "clock_tick":
        t = np.arange(int(2.4 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        sig = np.zeros_like(t)
        for idx, st in enumerate((0.0, 0.5, 1.0, 1.5, 2.0)):
            m = (t >= st) & (t < st + 0.08)
            lt = t[m] - st
            f = 1650 if idx % 2 == 0 else 1320
            sig[m] += (np.sin(2 * math.pi * f * lt) + 0.4 * rng.normal(0, 1, len(lt)).astype(np.float32)) * np.exp(-lt * 95)
        return (sig * 0.26).astype(np.float32), 0.72
    if name == "chapter_chime":
        t = np.arange(int(3.2 * SAMPLE_RATE), dtype=np.float32) / SAMPLE_RATE
        sig = (
            np.sin(2 * math.pi * 440.0 * t) * np.exp(-t * 1.2)
            + 0.55 * np.sin(2 * math.pi * 659.25 * t) * np.exp(-t * 1.5)
            + 0.30 * np.sin(2 * math.pi * 880.0 * t) * np.exp(-t * 2.1)
        ) * np.minimum(1.0, t / 0.025)
        return (sig * 0.25).astype(np.float32), 0.75
    return np.zeros(0, dtype=np.float32), 0.0


def build_cinematic_score(
    total_dur: float,
    sfx_cues: List[Tuple[float, str]],
    out_wav: Path,
    mood: str = "cosmic",
) -> Path:
    """Synthesize a warm, original, copyright-free stop-motion score + timed diegetic SFX."""
    total_dur = max(4.0, float(total_dur))
    n_samples = int(math.ceil(total_dur * SAMPLE_RATE))
    buf = np.zeros((n_samples, 2), dtype=np.float32)

    if mood == "dark_dread":
        # Adult tense atmospheric minor progressions (Black Mirror / Twilight Zone minimalism)
        progressions = [
            [
                [73.42, 110.00, 130.81, 174.61, 207.65],  # Dm(b5)/add9 moody dread
                [58.27, 116.54, 146.83, 174.61, 220.00],  # Bbmaj7 low suspense
                [98.00, 116.54, 146.83, 174.61, 220.00],  # Gm9
                [55.00, 110.00, 146.83, 164.81, 220.00],  # A7sus4
            ],
            [
                [65.41, 98.00, 116.54, 155.56, 196.00],   # Cm9
                [51.91, 103.83, 130.81, 155.56, 196.00],  # Abmaj7
                [87.31, 103.83, 130.81, 155.56, 174.61],  # Fm7
                [49.00, 98.00, 130.81, 146.83, 196.00],   # G7sus4
            ],
        ]
        bar_dur = 6.8
    else:
        # Cozy melancholic sci-fi chord progressions (Am9 - Fmaj7 - Cmaj7 - G6, etc.)
        progressions = [
            [
                [110.00, 164.81, 196.00, 246.94, 261.63],  # Am9
                [87.31, 130.81, 164.81, 196.00, 261.63],   # Fmaj7
                [130.81, 164.81, 196.00, 246.94, 293.66],  # Cmaj9
                [98.00, 146.83, 196.00, 246.94, 329.63],   # G6
            ],
            [
                [146.83, 174.61, 220.00, 261.63, 329.63],  # Dm9
                [110.00, 164.81, 196.00, 246.94, 329.63],  # Am7
                [87.31, 130.81, 174.61, 220.00, 261.63],   # Fmaj7
                [130.81, 196.00, 246.94, 329.63, 392.00],  # Cmaj7
            ],
        ]
        bar_dur = 5.4 if mood == "cosmic" else 6.0
    t = 0.0
    bar_idx = 0
    rng = np.random.default_rng(314)
    while t < total_dur:
        prog = progressions[(bar_idx // 8) % len(progressions)]
        chord = prog[bar_idx % len(prog)]
        # Warm analog space pad bed
        pad = _pad_chord(chord[:4], min(bar_dur + 1.4, total_dur - t + 0.5), amp=(0.16 if mood == "dark_dread" else 0.12))
        _mix_stereo(buf, t, pad, pan=-0.12 if bar_idx % 2 == 0 else 0.12, gain=1.0)
        # Sparse melancholic electric-piano notes
        arp_step = bar_dur / (2.0 if mood == "dark_dread" else 4.0)
        n_notes = 2 if mood == "dark_dread" else 4
        for ni in range(n_notes):
            nt = t + ni * arp_step + float(rng.uniform(-0.02, 0.02))
            if nt >= total_dur:
                break
            freq = chord[min(len(chord) - 1, (ni + (bar_idx % 2)) % len(chord))]
            if mood == "dark_dread":
                freq *= (2.0 if ni == 1 else 1.0)
            elif ni in (2, 3):
                freq *= 2.0
            note = _epiano_note(freq, min(4.6, total_dur - nt + 0.3), amp=(0.10 if mood == "dark_dread" else (0.15 if ni == 0 else 0.11)))
            _mix_stereo(buf, nt, note, pan=(-0.38 if ni % 2 == 0 else 0.38), gain=1.0)
        t += bar_dur
        bar_idx += 1

    # Subtle vinyl/tape warmth floor (very quiet)
    noise = rng.normal(0.0, 0.0018, size=(n_samples, 2)).astype(np.float32)
    buf += noise

    # Layer diegetic SFX cues at exact narration timestamps
    for cue_t, cue_name in sfx_cues:
        if not cue_name:
            continue
        wave_sfx, gain = _render_sfx(cue_name)
        if len(wave_sfx) > 0:
            _mix_stereo(buf, max(0.0, cue_t), wave_sfx, pan=0.0, gain=gain)

    # Gentle fade in/out
    fi = min(n_samples, int(1.4 * SAMPLE_RATE))
    fo = min(n_samples, int(2.6 * SAMPLE_RATE))
    if fi > 1:
        buf[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    if fo > 1:
        buf[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    # Soft limiter & 16-bit PCM write
    peak = float(np.max(np.abs(buf))) if n_samples > 0 else 1.0
    if peak > 0.92:
        buf *= 0.92 / peak
    pcm = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())
    return out_wav


def mix_master_audio(narration_wav: Path, score_wav: Path, out_wav: Path) -> Path:
    """Mix voice + sidechain-ducked cosmic score, mastered to -14 LUFS broadcast loudness."""
    fc = (
        "[1:a]volume=0.38,lowpass=f=4800[bed];"
        "[0:a]asplit=2[voice][sc];"
        "[bed][sc]sidechaincompress=threshold=0.025:ratio=4.5:attack=40:release=480:makeup=1.0[ducked];"
        "[voice][ducked]amix=inputs=2:duration=longest:dropout_transition=2:normalize=0,"
        "loudnorm=I=-14:TP=-1.0:LRA=11[aout]"
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-loglevel", "error",
            "-i", str(narration_wav), "-i", str(score_wav),
            "-filter_complex", fc, "-map", "[aout]",
            "-ar", str(SAMPLE_RATE), "-ac", "2", str(out_wav),
        ],
        check=True, timeout=120,
    )
    return out_wav
