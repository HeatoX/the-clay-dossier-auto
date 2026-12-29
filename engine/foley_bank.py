"""Zero-GPU Physical Cinema Foley Synthesizer (48 kHz stereo WAV) for Clay & Static.

Produces layered, realistic, atmospheric physical sound effects using filtered noise,
resonant cavities, stereo movement, and acoustic transients (NO toy sine beeps).
"""
from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SAMPLE_RATE = 48000


def _brown_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    w = rng.normal(0.0, 1.0, n).astype(np.float32)
    out = np.cumsum(w)
    out -= np.mean(out)
    mx = float(np.max(np.abs(out))) or 1.0
    return (out / mx).astype(np.float32)


def _pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    # Fast spectral 1/f shaping via rFFT
    w = rng.normal(0.0, 1.0, n).astype(np.float32)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    spec = np.fft.rfft(w)
    scale = 1.0 / np.maximum(1.0, np.sqrt(freqs + 20.0))
    spec *= scale
    out = np.fft.irfft(spec, n=n).astype(np.float32)
    mx = float(np.max(np.abs(out))) or 1.0
    return (out / mx).astype(np.float32)


def _bandpass_fft(sig: np.ndarray, f_lo: float, f_hi: float) -> np.ndarray:
    n = len(sig)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    spec = np.fft.rfft(sig)
    mask = np.clip((freqs - f_lo * 0.65) / max(1.0, f_lo * 0.35), 0.0, 1.0)
    mask *= np.clip((f_hi * 1.35 - freqs) / max(1.0, f_hi * 0.35), 0.0, 1.0)
    spec *= mask
    return np.fft.irfft(spec, n=n).astype(np.float32)


def _lowpass_fft(sig: np.ndarray, cutoff: float) -> np.ndarray:
    n = len(sig)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    spec = np.fft.rfft(sig)
    mask = 1.0 / (1.0 + (freqs / max(10.0, cutoff)) ** 2)
    spec *= mask
    return np.fft.irfft(spec, n=n).astype(np.float32)


def _add_mono(buf: np.ndarray, mono: np.ndarray, start_s: float, pan: float = 0.0, gain: float = 1.0) -> None:
    i0 = int(round(start_s * SAMPLE_RATE))
    if i0 >= len(buf) or len(mono) == 0:
        return
    if i0 < 0:
        mono = mono[-i0:]
        i0 = 0
    n = min(len(mono), len(buf) - i0)
    if n <= 0:
        return
    ang = (max(-1.0, min(1.0, pan)) + 1.0) * (math.pi / 4.0)
    buf[i0:i0 + n, 0] += mono[:n] * (math.cos(ang) * gain)
    buf[i0:i0 + n, 1] += mono[:n] * (math.sin(ang) * gain)


def _hollow_knock(rng: np.random.Generator, base_f: float = 148.0) -> np.ndarray:
    """Realistic heavy knock on hollow wooden frame / thick glass."""
    n = int(0.38 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    wood = (
        np.sin(2 * math.pi * base_f * t) * np.exp(-t * 28.0)
        + 0.52 * np.sin(2 * math.pi * (base_f * 2.15) * t) * np.exp(-t * 42.0)
        + 0.25 * np.sin(2 * math.pi * (base_f * 3.4) * t) * np.exp(-t * 65.0)
    )
    impact = _bandpass_fft(rng.normal(0, 1, n).astype(np.float32), 240, 1600) * np.exp(-t * 95.0)
    # Tiny dark room early reflection (~58ms)
    sig = (wood * 0.72 + impact * 0.85).astype(np.float32)
    refl = np.zeros_like(sig)
    d = int(0.058 * SAMPLE_RATE)
    if d < n:
        refl[d:] = sig[:-d] * 0.26
    return sig + refl


def _footstep_concrete(rng: np.random.Generator, weight: float = 1.0) -> np.ndarray:
    n = int(0.28 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    thump = np.sin(2 * math.pi * (78.0 * np.exp(-t * 18.0) + 42.0) * t) * np.exp(-t * 26.0)
    grit = _bandpass_fft(rng.normal(0, 1, n).astype(np.float32), 350, 2600) * np.exp(-t * 48.0)
    return ((thump * 0.65 + grit * 0.35) * weight).astype(np.float32)


def _metal_click(rng: np.random.Generator, pitch: float = 1.0) -> np.ndarray:
    n = int(0.11 * SAMPLE_RATE)
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    snap = _bandpass_fft(rng.normal(0, 1, n).astype(np.float32), 900 * pitch, 4800 * pitch) * np.exp(-t * 130.0)
    spring = np.sin(2 * math.pi * 1950 * pitch * t) * np.exp(-t * 95.0) * 0.25
    return (snap * 0.9 + spring).astype(np.float32)


def render_scene_foley(foley_key: str, duration: float, out_wav: Path, seed: int = 0) -> Path:
    """Render realistic layered stereo cinema Foley for a scene (0s GPU, deterministic)."""
    dur = max(0.8, float(duration))
    n = int(round(dur * SAMPLE_RATE))
    t = np.arange(n, dtype=np.float32) / SAMPLE_RATE
    rng = np.random.default_rng(abs(hash(f"{foley_key}|{seed}")) % 999983)
    buf = np.zeros((n, 2), dtype=np.float32)

    # Subtle physical room tone present in every shot so cuts never drop to digital dead zero
    room_l = _lowpass_fft(_brown_noise(n, rng), 260) * 0.09
    room_r = _lowpass_fft(_brown_noise(n, rng), 260) * 0.09
    buf[:, 0] += room_l
    buf[:, 1] += room_r

    if foley_key == "bedroom_alarm":
        # 60 Hz wall-socket hum + muffled distant digital pulse
        hum = (np.sin(2 * math.pi * 60 * t) * 0.08 + np.sin(2 * math.pi * 120 * t) * 0.03)
        _add_mono(buf, hum.astype(np.float32), 0.0, pan=-0.25, gain=0.9)
        p_t = 0.35
        while p_t < dur - 0.5:
            pn = int(0.18 * SAMPLE_RATE)
            pt = np.arange(pn, dtype=np.float32) / SAMPLE_RATE
            env = np.minimum(1.0, pt / 0.015) * np.exp(-pt * 14.0)
            blip = _lowpass_fft((np.sin(2 * math.pi * 520 * pt) + 0.18 * np.sin(2 * math.pi * 1040 * pt)) * env, 1200)
            _add_mono(buf, blip, p_t, pan=0.22, gain=0.22)
            p_t += 1.05

    elif foley_key == "bedsheet_silence":
        # Soft cloth rustle + faint anxious ear-ringing harmonic
        cloth = _bandpass_fft(_pink_noise(n, rng), 500, 2800)
        env = np.exp(-((t - 0.85) / 0.48) ** 2) * 0.28 + np.exp(-((t - min(dur - 0.6, 2.3)) / 0.42) ** 2) * 0.16
        _add_mono(buf, cloth * env, 0.0, pan=-0.15, gain=0.9)
        ring = np.sin(2 * math.pi * 3420 * t) * np.minimum(1.0, t / 1.4) * 0.016
        _add_mono(buf, ring.astype(np.float32), 0.0, pan=0.0, gain=1.0)

    elif foley_key == "phone_void":
        # Crisp muted phone glass tap + dead silence line hiss
        tap_n = int(0.12 * SAMPLE_RATE)
        tt = np.arange(tap_n, dtype=np.float32) / SAMPLE_RATE
        tap = _bandpass_fft(rng.normal(0, 1, tap_n).astype(np.float32), 1200, 4200) * np.exp(-tt * 140)
        _add_mono(buf, tap * 0.5, min(0.9, dur * 0.3), pan=0.1, gain=0.8)
        hiss = _bandpass_fft(_pink_noise(n, rng), 800, 3200) * np.exp(-t * 0.45) * 0.055
        _add_mono(buf, hiss, 0.0, pan=0.0, gain=1.0)

    elif foley_key == "hallway_door":
        # Creaking wooden hinge + 3 slow heavy footsteps
        cn = min(n, int(1.35 * SAMPLE_RATE))
        ct = np.arange(cn, dtype=np.float32) / SAMPLE_RATE
        creak_f = 190 + 48 * np.sin(ct * 5.2) + 22 * np.sin(ct * 13.0)
        creak = np.sin(2 * math.pi * np.cumsum(creak_f) / SAMPLE_RATE)
        creak = _bandpass_fft((creak + 0.3 * _pink_noise(cn, rng)).astype(np.float32), 380, 1650)
        cenv = np.minimum(1.0, ct / 0.14) * np.exp(-ct * 1.4) * (0.65 + 0.35 * np.sin(ct * 26.0))
        _add_mono(buf, creak * cenv * 0.24, 0.2, pan=-0.35, gain=1.0)
        for fi, ft in enumerate((1.25, 2.05, 2.85)):
            if ft < dur - 0.3:
                _add_mono(buf, _footstep_concrete(rng, 0.9 - fi * 0.08), ft, pan=(-0.18 if fi % 2 == 0 else 0.18), gain=0.58)

    elif foley_key == "empty_city_wind":
        # Wide stereo howling urban wind
        wl = _bandpass_fft(_pink_noise(n, rng), 180, 680)
        wr = _bandpass_fft(_pink_noise(n, rng), 210, 740)
        sw_l = 0.55 + 0.45 * np.sin(2 * math.pi * 0.21 * t)
        sw_r = 0.55 + 0.45 * np.sin(2 * math.pi * 0.19 * t + 1.4)
        buf[:, 0] += wl * sw_l * 0.34
        buf[:, 1] += wr * sw_r * 0.34
        whistle = _bandpass_fft(_pink_noise(n, rng), 650, 960) * (0.35 + 0.65 * np.sin(2 * math.pi * 0.17 * t + 0.6)) * 0.11
        _add_mono(buf, whistle, 0.0, pan=0.2, gain=1.0)

    elif foley_key == "diner_hum":
        # Empty diner refrigerator drone + 2 echoing sink water drops
        fridge = (np.sin(2 * math.pi * 118 * t) * 0.09 + np.sin(2 * math.pi * 236 * t) * 0.03)
        fridge += _lowpass_fft(_brown_noise(n, rng), 190) * 0.06
        _add_mono(buf, fridge.astype(np.float32), 0.0, pan=-0.3, gain=0.95)
        for dt in (0.9, min(dur - 0.5, 2.35)):
            dn = int(0.18 * SAMPLE_RATE)
            dtt = np.arange(dn, dtype=np.float32) / SAMPLE_RATE
            f_drop = 980 + 1850 * (dtt / 0.18)
            drop = np.sin(2 * math.pi * np.cumsum(f_drop) / SAMPLE_RATE) * np.exp(-dtt * 38.0) * 0.22
            _add_mono(buf, drop.astype(np.float32), dt, pan=0.32, gain=1.0)

    elif foley_key == "street_groan":
        # Distant hollow metallic building groan + cold wind
        wind = _bandpass_fft(_pink_noise(n, rng), 160, 620) * 0.28
        _add_mono(buf, wind, 0.0, pan=0.0, gain=1.0)
        gf = 68.0 - 11.0 * (t / max(0.5, dur))
        groan = _bandpass_fft(np.sin(2 * math.pi * np.cumsum(gf) / SAMPLE_RATE).astype(np.float32), 55, 280)
        genv = np.exp(-((t - dur * 0.52) / (dur * 0.26)) ** 2) * 0.30
        _add_mono(buf, groan * genv, 0.0, pan=-0.25, gain=1.0)

    elif foley_key == "grid_spark":
        # Heavy transformer 120 Hz buzz + crisp electrical arc crackles
        buzz = (
            np.sin(2 * math.pi * 120 * t) * 0.12
            + np.sin(2 * math.pi * 240 * t) * 0.06
            + np.sin(2 * math.pi * 360 * t) * 0.03
        )
        _add_mono(buf, buzz.astype(np.float32), 0.0, pan=0.18, gain=0.9)
        for st in (0.75, 1.55, 2.25):
            if st < dur - 0.25:
                sn = int(0.16 * SAMPLE_RATE)
                stt = np.arange(sn, dtype=np.float32) / SAMPLE_RATE
                arc = _bandpass_fft(rng.normal(0, 1, sn).astype(np.float32), 1800, 7500) * np.exp(-stt * 48.0)
                arc *= (0.5 + 0.5 * np.sign(np.sin(stt * 240)))
                _add_mono(buf, arc * 0.45, st, pan=0.25, gain=1.0)

    elif foley_key == "basement_gear":
        # Cardboard box scrape + crisp metallic flashlight double-click
        scrape = _bandpass_fft(_pink_noise(n, rng), 320, 1450) * np.exp(-((t - 0.7) / 0.35) ** 2) * 0.26
        _add_mono(buf, scrape, 0.0, pan=-0.22, gain=1.0)
        _add_mono(buf, _metal_click(rng, 1.0), min(dur - 0.4, 1.65), pan=0.18, gain=0.72)
        _add_mono(buf, _metal_click(rng, 1.18), min(dur - 0.2, 1.80), pan=0.18, gain=0.52)

    elif foley_key == "blackout_drop":
        # Deep cinema sub-bass shutdown drop + hollow wind rushing in
        f_drop = 96.0 * np.exp(-t * 0.78) + 28.0
        phase = 2.0 * math.pi * np.cumsum(f_drop) / SAMPLE_RATE
        drop_env = np.minimum(1.0, t / 0.08) * np.exp(-t * 0.55)
        sub = (np.sin(phase) * 0.52 + np.sin(phase * 2.0) * 0.16) * drop_env
        wind = _bandpass_fft(_pink_noise(n, rng), 150, 560) * np.minimum(1.0, t / 1.5) * 0.28
        _add_mono(buf, sub.astype(np.float32), 0.1, pan=0.0, gain=0.92)
        _add_mono(buf, wind, 0.0, pan=0.1, gain=0.9)

    elif foley_key == "radio_crack":
        # Authentic analog AM radio static sweep + faint carrier tuning whistle
        stat = _bandpass_fft(_pink_noise(n, rng), 700, 4600)
        burst_env = 0.08 + 0.36 * np.minimum(1.0, np.maximum(0.0, (t - 0.45) / 0.35))
        burst_env *= (0.72 + 0.28 * np.sin(t * 21.0 + np.sin(t * 5.0)))
        sweep_f = 1600 - 950 * np.sin(t * 1.45)
        het = np.sin(2 * math.pi * np.cumsum(sweep_f) / SAMPLE_RATE) * np.exp(-((t - 1.35) / 0.55) ** 2) * 0.06
        _add_mono(buf, (stat * burst_env + het).astype(np.float32), 0.0, pan=0.22, gain=0.85)

    elif foley_key == "shortwave_whisper":
        # Gritty shortwave hiss + slow ominous rhythmic dead-channel pulse
        stat = _bandpass_fft(_pink_noise(n, rng), 600, 3900) * 0.22
        pulse = (0.5 + 0.5 * np.sin(2 * math.pi * 0.85 * t)) * 0.14
        low = _lowpass_fft(np.sin(2 * math.pi * 92 * t).astype(np.float32), 200) * pulse
        _add_mono(buf, (stat + low).astype(np.float32), 0.0, pan=0.0, gain=0.88)

    elif foley_key == "glass_knock":
        # Dread sub-bass tension rumble + TWO slow chilling heavy knocks at the end!
        rumble = _lowpass_fft(_brown_noise(n, rng), 115) * np.minimum(1.0, t / 1.2) * 0.34
        buf[:, 0] += rumble
        buf[:, 1] += rumble * 0.92
        k1 = max(0.6, dur - 1.55)
        k2 = max(0.95, dur - 0.92)
        _add_mono(buf, _hollow_knock(rng, 142.0), k1, pan=0.38, gain=1.0)
        _add_mono(buf, _hollow_knock(rng, 152.0), k2, pan=0.42, gain=0.95)

    elif foley_key == "prison_bars":
        # Heavy echoing iron cell-door slam + distant cold San Francisco Bay foghorn
        slam_n = int(0.95 * SAMPLE_RATE)
        st = np.arange(slam_n, dtype=np.float32) / SAMPLE_RATE
        clang = (
            np.sin(2 * math.pi * 165 * st) * np.exp(-st * 7.5)
            + 0.65 * np.sin(2 * math.pi * 318 * st) * np.exp(-st * 9.0)
            + 0.42 * np.sin(2 * math.pi * 645 * st) * np.exp(-st * 13.0)
            + 0.85 * _bandpass_fft(rng.normal(0, 1, slam_n).astype(np.float32), 260, 2200) * np.exp(-st * 28.0)
        ).astype(np.float32)
        _add_mono(buf, clang * 0.58, 0.25, pan=-0.1, gain=0.95)
        _add_mono(buf, clang * 0.22, 0.48, pan=0.35, gain=0.8)
        horn = (np.sin(2 * math.pi * 78 * t) + 0.4 * np.sin(2 * math.pi * 117 * t)) * np.exp(-((t - dur * 0.68) / 0.85) ** 2) * 0.18
        _add_mono(buf, horn.astype(np.float32), 0.0, pan=0.28, gain=0.9)

    elif foley_key == "guard_footsteps":
        # Heavy leather boots echoing slowly down stone cellblock + faint key ring jingle
        ft = 0.25
        idx_step = 0
        while ft < dur - 0.35:
            _add_mono(buf, _footstep_concrete(rng, 0.92), ft, pan=(-0.22 if idx_step % 2 == 0 else 0.22), gain=0.68)
            if idx_step % 2 == 1:
                kn = int(0.18 * SAMPLE_RATE)
                kt = np.arange(kn, dtype=np.float32) / SAMPLE_RATE
                keys = _bandpass_fft(rng.normal(0, 1, kn).astype(np.float32), 3400, 9200) * np.exp(-kt * 26.0) * 0.26
                _add_mono(buf, keys, ft + 0.08, pan=0.3, gain=0.9)
            ft += 0.78
            idx_step += 1

    elif foley_key == "spoon_scrape":
        # Gritty metal spoon scraping dry concrete vent + subtle plaster crumble
        ft = 0.18
        while ft < dur - 0.45:
            sn = int(0.42 * SAMPLE_RATE)
            stt = np.arange(sn, dtype=np.float32) / SAMPLE_RATE
            scrape = _bandpass_fft(_pink_noise(sn, rng), 1100, 4400) * np.sin(math.pi * stt / 0.42) ** 1.4
            _add_mono(buf, scrape * 0.36, ft, pan=0.12, gain=0.95)
            crumbs = _bandpass_fft(rng.normal(0, 1, sn).astype(np.float32), 1800, 5800) * np.exp(-((stt - 0.28) / 0.06) ** 2) * 0.14
            _add_mono(buf, crumbs, ft, pan=-0.18, gain=0.8)
            ft += 0.68

    elif foley_key == "raincoat_glue":
        # Muffled rubberized raincoat fabric rustle + quiet tense night room hum
        rub = _bandpass_fft(_pink_noise(n, rng), 420, 2100)
        mod = 0.35 + 0.65 * np.maximum(0.0, np.sin(t * 2.9 + np.sin(t * 1.1)))
        _add_mono(buf, rub * mod * 0.24, 0.0, pan=-0.15, gain=0.9)
        low_t = (np.sin(2 * math.pi * 62 * t) * 0.09).astype(np.float32)
        _add_mono(buf, low_t, 0.0, pan=0.0, gain=0.8)

    elif foley_key == "bay_waves":
        # Dark choppy ocean surf lapping + cold stereo wind + haunting foghorn
        surf_l = _lowpass_fft(_pink_noise(n, rng), 580) * (0.45 + 0.55 * np.sin(2 * math.pi * 0.34 * t) ** 2) * 0.38
        surf_r = _lowpass_fft(_pink_noise(n, rng), 620) * (0.45 + 0.55 * np.sin(2 * math.pi * 0.31 * t + 1.1) ** 2) * 0.38
        buf[:, 0] += surf_l
        buf[:, 1] += surf_r
        wind = _bandpass_fft(_pink_noise(n, rng), 210, 860) * 0.20
        _add_mono(buf, wind, 0.0, pan=0.0, gain=0.9)
        horn = (np.sin(2 * math.pi * 73.4 * t) + 0.48 * np.sin(2 * math.pi * 110.1 * t)) * np.exp(-((t - dur * 0.55) / 0.95) ** 2) * 0.22
        _add_mono(buf, horn.astype(np.float32), 0.0, pan=-0.28, gain=0.9)

    elif foley_key == "case_stamp":
        # Paper folder slide + heavy wooden stamp thump + deep low resolve drone
        slide = _bandpass_fft(_pink_noise(n, rng), 650, 2900) * np.exp(-((t - 0.55) / 0.28) ** 2) * 0.24
        _add_mono(buf, slide, 0.0, pan=-0.12, gain=0.9)
        _add_mono(buf, _hollow_knock(rng, 108.0), min(dur - 0.6, 1.55), pan=0.05, gain=0.95)
        drone = np.sin(2 * math.pi * 55 * t) * np.minimum(1.0, t / 0.8) * np.exp(-np.maximum(0.0, t - 1.6) * 0.45) * 0.24
        _add_mono(buf, drone.astype(np.float32), 0.0, pan=0.0, gain=0.9)

    else:
        wind = _bandpass_fft(_pink_noise(n, rng), 180, 620) * 0.18
        _add_mono(buf, wind, 0.0, pan=0.0, gain=1.0)

    # Smooth 65ms edge fades for click-free cuts
    fade = min(n // 4, int(0.065 * SAMPLE_RATE))
    if fade > 1:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
        buf[:fade] *= ramp
        buf[-fade:] *= ramp[::-1]

    peak = float(np.max(np.abs(buf))) if n > 0 else 1.0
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
