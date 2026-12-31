"""Curated catalog of 40 real historical cases + infinite Gemini expander for The Clay Dossier."""
from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any, Dict, List, Optional

logger = logging.getLogger("ClayDossier.Cases")

PILLARS = ("escapes", "survival", "heists", "mysteries")

VALID_FOLEY_KEYS = (
    "prison_bars", "guard_footsteps", "spoon_scrape", "raincoat_glue", "bay_waves",
    "case_stamp", "bedroom_alarm", "bedsheet_silence", "phone_void", "hallway_door",
    "empty_city_wind", "diner_hum", "street_groan", "grid_spark", "basement_gear",
    "blackout_drop", "radio_crack", "shortwave_whisper", "glass_knock",
)

TRUE_CASES_CATALOG: List[Dict[str, str]] = [
    # ESCAPES (10)
    {"title": "Escape From Alcatraz (1962)", "pillar": "escapes", "year": "1962", "hook": "Three men vanished from Alcatraz using sharpened spoons, soap dummy heads, and a raft glued from fifty raincoats."},
    {"title": "The Great Escape — Stalag Luft III (1944)", "pillar": "escapes", "year": "1944", "hook": "Seventy-six Allied prisoners dug three hidden tunnels thirty feet beneath a Nazi prison camp."},
    {"title": "The Colditz Glider Escape (1945)", "pillar": "escapes", "year": "1945", "hook": "Inside a heavily guarded German castle, prisoners secretly built a full-sized wooden glider out of bedsheets and porridge glue."},
    {"title": "The Helicopter Escape From La Santé (1986)", "pillar": "escapes", "year": "1986", "hook": "A woman spent months taking secret flying lessons so she could land a helicopter on a Paris prison roof and lift her husband out."},
    {"title": "Billy Hayes — Escape From Imrali (1975)", "pillar": "escapes", "year": "1975", "hook": "Trapped on a Turkish prison island, one man swam through a freezing storm and stole a rowboat in total darkness."},
    {"title": "The 1979 East Berlin Hot Air Balloon Escape", "pillar": "escapes", "year": "1979", "hook": "Two families stitched hundreds of scrap bedsheets into a homemade hot air balloon to fly over the Iron Curtain at night."},
    {"title": "The Tunnel of the Mexican Prison — Altiplano (2015)", "pillar": "escapes", "year": "2015", "hook": "Engineers dug a ventilated mile-long tunnel straight into the exact blind spot of a maximum-security shower drain."},
    {"title": "Pascal Payet — Three Helicopter Jailbreaks", "pillar": "escapes", "year": "2001", "hook": "Only one prisoner in modern history managed to escape high-security French prisons by helicopter three separate times."},
    {"title": "The 1951 Escape From Fort Monmouth", "pillar": "escapes", "year": "1951", "hook": "Two prisoners squeezed through a heating duct no wider than a breadbox and walked past armed towers in stolen coats."},
    {"title": "The Wooden Horse Escape (1943)", "pillar": "escapes", "year": "1943", "hook": "Every single morning, prisoners vaulted over a hollow wooden gym horse while a hidden man silently dug a tunnel underneath."},

    # SURVIVAL (10)
    {"title": "Andes Flight 571 (1972)", "pillar": "survival", "year": "1972", "hook": "Sixteen survivors endured seventy-two days at twelve thousand feet in sub-zero Andean snow with zero rescue in sight."},
    {"title": "438 Days Lost at Sea (2012)", "pillar": "survival", "year": "2012", "hook": "One fisherman drifted six thousand seven hundred miles across the Pacific Ocean in a tiny damaged fiberglass boat."},
    {"title": "Michel Siffre — 205 Days Underground Without a Clock (1972)", "pillar": "survival", "year": "1972", "hook": "A scientist sealed himself inside a pitch-black Texas cave for over six months with no watch, no sun, and no human contact."},
    {"title": "The Chernobyl Divers (1986)", "pillar": "survival", "year": "1986", "hook": "Three engineers waded into dark radioactive water beneath a melting nuclear reactor to open two valves by hand."},
    {"title": "Tham Luang Cave Rescue (2018)", "pillar": "survival", "year": "2018", "hook": "Twelve boys and their coach waited nine pitch-black days inside a flooded Thai mountain cave with oxygen falling fast."},
    {"title": "Juliane Koepcke — Falling 10,000 Feet Into the Amazon (1971)", "pillar": "survival", "year": "1971", "hook": "After her plane broke apart in lightning, a seventeen-year-old fell strapped to her seat into the Amazon rainforest—and walked out alive."},
    {"title": "Harrison Okene — 60 Hours Under the Atlantic (2013)", "pillar": "survival", "year": "2013", "hook": "A ship's cook survived nearly three days inside a four-foot air pocket ninety feet beneath the ocean floor in freezing blackness."},
    {"title": "Ernest Shackleton — Endurance (1915)", "pillar": "survival", "year": "1915", "hook": "After Antarctic pack ice crushed their wooden ship, twenty-eight men drifted on frozen sea slabs for nearly two years."},
    {"title": "Aron Ralston — 127 Hours (2003)", "pillar": "survival", "year": "2003", "hook": "Pinned by an eight-hundred-pound boulder in a silent Utah slot canyon, one climber survived five days with half a liter of water."},
    {"title": "The Copiapó Mine Collapse (2010)", "pillar": "survival", "year": "2010", "hook": "Thirty-three miners stayed trapped half a mile beneath solid desert rock for sixty-nine days on two spoonfuls of tuna every forty-eight hours."},

    # HEISTS (10)
    {"title": "D.B. Cooper — The Vanishing Skyjacker (1971)", "pillar": "heists", "year": "1971", "hook": "A calm man in a dark suit hijacked Flight 305, demanded two hundred thousand dollars, and parachuted into freezing rain forever."},
    {"title": "The Gardner Museum Heist (1990)", "pillar": "heists", "year": "1990", "hook": "Two men dressed as Boston police officers walked out with five hundred million dollars in masterpieces—leaving empty wooden frames behind."},
    {"title": "The Antwerp Diamond Heist (2003)", "pillar": "heists", "year": "2003", "hook": "Thieves defeated ten layers of biometric locks, heat sensors, and Doppler radar using hairspray, tape, and a half-eaten salami sandwich."},
    {"title": "The Great Train Robbery (1963)", "pillar": "heists", "year": "1963", "hook": "Fifteen bandits rigged a single railroad signal with a glove and battery to stop the Glasgow Mail train and steal millions."},
    {"title": "The Banco Central Tunnel Heist (2005)", "pillar": "heists", "year": "2005", "hook": "Posing as a synthetic-grass company, thieves dug a reinforced tunnel beneath a Brazilian bank vault and carried out three tons of cash."},
    {"title": "The Hatton Garden Vault Heist (2015)", "pillar": "heists", "year": "2015", "hook": "A crew of retired British burglars climbed down a London elevator shaft and drilled through two feet of solid concrete during Easter weekend."},
    {"title": "The 1911 Theft of the Mona Lisa", "pillar": "heists", "year": "1911", "hook": "One museum glazier simply hid inside a Louvre broom closet overnight, slipped the painting beneath his white smock, and walked outside."},
    {"title": "The Stockholm Helicopter Cash Heist (2009)", "pillar": "heists", "year": "2009", "hook": "Thieves dropped a stolen Bell helicopter onto a Swedish cash depot roof, placed decoy bombs outside police hangars, and vanished."},
    {"title": "The Lufthansa Heist (1978)", "pillar": "heists", "year": "1978", "hook": "At 3:12 AM inside JFK Airport's cargo vault, six masked men emptied five million dollars in untraceable cash in sixty-four minutes."},
    {"title": "The Vault of Brussels Airport (2013)", "pillar": "heists", "year": "2013", "hook": "Eight men rammed through an airport fence disguised as police and seized fifty million dollars in diamonds in under five minutes."},

    # MYSTERIES (10)
    {"title": "The Flannan Isles Lighthouse Vanishing (1900)", "pillar": "mysteries", "year": "1900", "hook": "Three experienced Scottish lighthouse keepers vanished from a locked island rock—leaving an untouched meal and a stopped clock behind."},
    {"title": "The Dyatlov Pass Incident (1959)", "pillar": "mysteries", "year": "1959", "hook": "Nine experienced hikers slashed their own tent from the inside and fled barefoot into minus-thirty-degree Siberian darkness."},
    {"title": "The Mary Celeste Ghost Ship (1872)", "pillar": "mysteries", "year": "1872", "hook": "Found drifting silently across the Atlantic with full sails, untouched cargo, and warm dry bunks—yet all ten people aboard were gone."},
    {"title": "The Somerton Man (1948)", "pillar": "mysteries", "year": "1948", "hook": "An unidentified man lay dead on an Australian beach with every clothing label cut off and a torn scrap reading 'Tamam Shud' hidden in his pocket."},
    {"title": "The WOW! Signal (1977)", "pillar": "mysteries", "year": "1977", "hook": "For exactly seventy-two seconds, a radio telescope in Ohio recorded a narrowband signal from deep space that never repeated again."},
    {"title": "The Hinterkaifeck Farm Case (1922)", "pillar": "mysteries", "year": "1922", "hook": "Days before the entire family disappeared, the farmer spotted a single set of footprints in fresh snow leading into his barn—and none coming back out."},
    {"title": "The Sodder Children Disappearance (1945)", "pillar": "mysteries", "year": "1945", "hook": "On Christmas Eve, a house burned straight to the ground—yet investigators never found a single trace of the five missing children inside the ashes."},
    {"title": "The Yuba County Five (1978)", "pillar": "mysteries", "year": "1978", "hook": "Five men abandoned a perfectly working car on a snowy mountain road thirty miles off course and walked straight into a pitch-black forest."},
    {"title": "The Ourang Medan Distress Call (1947)", "pillar": "mysteries", "year": "1947", "hook": "A Morse code message screamed across the Malacca Strait: 'All officers including captain dead... I die.' Then static swallowed the channel."},
    {"title": "The Lead Masks of Vintém Hill (1966)", "pillar": "mysteries", "year": "1966", "hook": "Two Brazilian technicians were found atop a foggy hill wearing matching suits, crude lead eye masks, and holding a cryptic notebook."},
]


def _get_gemini_keys() -> List[str]:
    """Collect all unique non-empty Gemini API keys without ever logging them."""
    keys: List[str] = []
    for var in ("GEMINI_API_KEY", "GEMINI_API_KEY_1", "GEMINI_API_KEY_2", "GEMINI_API_KEY_3", "GEMINI_BACKUP_KEY"):
        val = os.getenv(var, "").strip()
        if val and val not in keys:
            keys.append(val)
    return keys


def _gemini_generate_json(
    prompt: str,
    temperature: float = 0.55,
    max_output_tokens: int = 8192,
) -> Optional[Dict[str, Any]]:
    """Call Gemini rotating across all keys & models with exponential backoff on 503/429/504."""
    keys = _get_gemini_keys()
    if not keys:
        return None
    from google import genai
    from google.genai import types

    models = ("gemini-2.5-flash", "gemini-flash-latest", "gemini-flash-lite-latest")
    delays = (0, 8, 20)
    http_opts = types.HttpOptions(api_version="v1beta", timeout=60_000)

    for round_idx, delay in enumerate(delays, 1):
        if delay > 0:
            logger.info("Gemini retry round %d/%d after %ds backoff...", round_idx, len(delays), delay)
            time.sleep(delay)
        for model_id in models:
            for k_idx, api_key in enumerate(keys, 1):
                try:
                    client = genai.Client(api_key=api_key, http_options=http_opts)
                    resp = client.models.generate_content(
                        model=model_id,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            temperature=temperature,
                            max_output_tokens=max_output_tokens,
                        ),
                    )
                    raw = (resp.text or "").strip()
                    if raw.startswith("```"):
                        raw = re.sub(r"^```(?:json)?\s*", "", raw, flags=re.IGNORECASE)
                        raw = re.sub(r"\s*```$", "", raw).strip()
                    data = json.loads(raw)
                    if isinstance(data, dict):
                        logger.info("Gemini JSON OK via %s (k#%d, round %d)", model_id, k_idx, round_idx)
                        return data
                except Exception as exc:
                    logger.warning(
                        "Gemini %s (k#%d, r%d) failed: %s",
                        model_id, k_idx, round_idx, str(exc)[:110],
                    )
    return None


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def pick_next_case(state: Dict[str, Any], forced_title: str = "") -> Dict[str, str]:
    """Select the next unused real historical case rotating evenly across all 4 pillars."""
    used_norms = {_norm(t) for t in state.get("used_cases", [])}

    if forced_title:
        fn = _norm(forced_title)
        for c in TRUE_CASES_CATALOG:
            if _norm(c["title"]) == fn or fn in _norm(c["title"]):
                return dict(c)
        return {"title": forced_title.strip(), "pillar": "mysteries", "year": "", "hook": f"True documented case file: {forced_title.strip()}."}

    # Round-robin pillars starting right after last_pillar_idx
    last_idx = int(state.get("last_pillar_idx", -1))
    for offset in range(1, len(PILLARS) + 1):
        pillar = PILLARS[(last_idx + offset) % len(PILLARS)]
        candidates = [c for c in TRUE_CASES_CATALOG if c["pillar"] == pillar and _norm(c["title"]) not in used_norms]
        if candidates:
            state["last_pillar_idx"] = (last_idx + offset) % len(PILLARS)
            return dict(candidates[0])

    # All 40 curated cases used -> expand infinitely via Gemini avoiding used_cases!
    avoid = ", ".join(state.get("used_cases", [])[-50:])
    prompt = (
        "Suggest ONE real, well-documented, fascinating historical case (prison escape, extreme survival, impossible heist, or unsolved mystery) "
        f"suitable for an adult stop-motion documentary. Do NOT repeat any of these: {avoid}.\n"
        'Return ONLY JSON: {"title":"... (YEAR)","pillar":"escapes|survival|heists|mysteries","year":"YYYY","hook":"One gripping factual sentence."}'
    )
    d = _gemini_generate_json(prompt, temperature=0.8, max_output_tokens=1024)
    if isinstance(d, dict) and d.get("title"):
        return {
            "title": str(d["title"]).strip(),
            "pillar": str(d.get("pillar", "mysteries")).strip(),
            "year": str(d.get("year", "")).strip(),
            "hook": str(d.get("hook", "")).strip(),
        }

    # Final safe wrap-around (oldest case)
    return dict(TRUE_CASES_CATALOG[len(state.get("history", [])) % len(TRUE_CASES_CATALOG)])


def _sanitize_foley(key: str, pillar: str) -> str:
    k = (key or "").strip().lower()
    if k in VALID_FOLEY_KEYS:
        return k
    return {
        "escapes": "prison_bars",
        "survival": "empty_city_wind",
        "heists": "case_stamp",
        "mysteries": "radio_crack",
    }.get(pillar, "empty_city_wind")


def build_case_storyboard(case_meta: Dict[str, str], mode: str = "short", case_num: int = 1) -> Dict[str, Any]:
    """Generate a full production-ready storyboard for a real historical case (short=10 cuts, long=16 cuts/3 chapters, 5-6 min)."""
    from engine import stories_catalog

    title = case_meta["title"]
    pillar = case_meta.get("pillar", "mysteries")
    hook = case_meta.get("hook", "")

    # Handcrafted flagship Episode #001 Short ONLY
    if mode == "short" and "alcatraz" in title.lower():
        return dict(stories_catalog.SHORT_V4_ALCATRAZ_1962)

    is_short = (mode == "short")
    n_scenes = 10 if is_short else 16
    min_segs = 6 if is_short else 14
    min_words = 85 if is_short else 460
    word_guide = (
        "12-19 words per narration line (~60-72s total)"
        if is_short
        else "42-50 words per narration line (~680-780 words total, 5.2-6.2 minutes total, split evenly across 3 chapters: chapter 0, 1, 2)"
    )
    chap_note = "" if is_short else (
        'Also include "chapters":[{"num":"I","title":"..."},{"num":"II","title":"..."},{"num":"III","title":"..."}] '
        'and set "chapter":0|1|2 on each segment, with "insert_gap_before":3.0 on the first segment of chapter 1 and 2, '
        'and "animate":"wan22" on exactly 8 dramatic hero shots (the rest "diorama").'
    )
    prompt = (
        "You are the head documentary director for 'The Clay Dossier', an ADULT English YouTube channel "
        "(tone: Fern / Lemmino) reconstructing 100% REAL documented historical cases in raw gritty handmade "
        "matte plasticine clay, corrugated brown cardboard, and bare tungsten lamp lighting at 12 FPS.\n\n"
        f"CASE FILE #{case_num:03d}: {title}\nPillar: {pillar}\nHook: {hook}\nFormat: {'9:16 Short' if is_short else '16:9 Long Documentary (5-6 minutes)'}\n"
        f"Scenes required: exactly {n_scenes}. Narration length: {word_guide}.\n{chap_note}\n\n"
        "STRICT VISUAL & FACTUAL RULES:\n"
        f"- Stay 100% faithful to the REAL case '{title}'. Do NOT mention unrelated cases like Alcatraz unless the title IS Alcatraz.\n"
        "- Define ONE realistic adult 'hero_ref_prompt' matching the real protagonist's era/clothing in crude lumpy matte plasticine clay (NOT chibi, NOT Pixar, tiny matte black eyes with zero gloss).\n"
        "- On character shots set use_kontext=true and start prompt with 'Keep the exact same raw hand-molded matte plasticine man/woman from the input image...'.\n"
        "- On prop/environment shots set use_kontext=false and explicitly include 'no people, no hands, no cars, no readable text'.\n"
        f"- Pick 'foley_key' ONLY from: {', '.join(VALID_FOLEY_KEYS)}.\n"
        "- Pick 'light_fx' ONLY from: warm_flicker, red_alarm_pulse, blackout_cascade, lights_restore, aurora_shimmer.\n"
        "- Pick 'cam_mode' ONLY from: push_in, pull_out, pan_right, pan_left, tilt_up.\n\n"
        "Return ONLY valid JSON:\n"
        '{"title":"...","yt_title":"...","yt_description":"...","tags":["..."],"hero_ref_prompt":"...",'
        '"chapters":[...],"segments":[{"id":"s01","chapter":0,"use_kontext":false,"animate":"wan22",'
        '"foley_key":"...","light_fx":"warm_flicker","cam_mode":"push_in","text":"...","prompt":"...","motion_prompt":"..."}]}'
    )

    for pass_idx in range(1, 3):
        data = _gemini_generate_json(prompt, temperature=0.55 if pass_idx == 1 else 0.45, max_output_tokens=8192)
        if not isinstance(data, dict):
            continue
        segs = data.get("segments") or []
        if not isinstance(segs, list) or len(segs) < min_segs:
            logger.warning(
                "Storyboard pass %d rejected for '%s': only %d segments (need >= %d)",
                pass_idx, title, len(segs) if isinstance(segs, list) else 0, min_segs,
            )
            continue

        combined_text = " ".join(str(s.get("text", "")) for s in segs if isinstance(s, dict))
        word_count = len(combined_text.split())
        if word_count < min_words:
            logger.warning(
                "Storyboard pass %d rejected for '%s': only %d words (need >= %d)",
                pass_idx, title, word_count, min_words,
            )
            continue

        if "alcatraz" not in title.lower() and "alcatraz" in combined_text.lower():
            logger.warning(
                "Storyboard pass %d rejected for '%s': cross-case Alcatraz contamination detected",
                pass_idx, title,
            )
            continue

        # Normalize valid storyboard
        for idx, s in enumerate(segs):
            s["id"] = f"s{idx + 1:02d}"
            s["foley_key"] = _sanitize_foley(s.get("foley_key", ""), pillar)
            s.setdefault("pause_before", 0.14 if is_short else 0.25)
            s.setdefault("pause_after", 0.28 if is_short else 0.55)
            s.setdefault("light_fx", "warm_flicker")
            s.setdefault("cam_mode", "push_in")
            s.setdefault("use_kontext", False)
            if is_short:
                s.setdefault("animate", "wan22")
            else:
                s["chapter"] = int(s["chapter"]) if str(s.get("chapter", "")).isdigit() and int(s["chapter"]) in (0, 1, 2) else min(2, idx * 3 // max(1, len(segs)))

        if not is_short:
            # Ensure valid 3 chapters and chapter transition gaps
            raw_ch = data.get("chapters") or []
            roman = ("I", "II", "III")
            if not (isinstance(raw_ch, list) and len(raw_ch) >= 3):
                data["chapters"] = [
                    {"num": "I", "title": "The Incident"},
                    {"num": "II", "title": "Into the Storm"},
                    {"num": "III", "title": "The Reckoning"},
                ]
            else:
                data["chapters"] = [
                    {"num": str(raw_ch[i].get("num") or roman[i]), "title": str(raw_ch[i].get("title") or f"Part {roman[i]}")}
                    for i in range(3)
                ]
            seen_ch = set()
            for s in segs:
                ch_i = int(s.get("chapter", 0))
                if ch_i in (1, 2) and ch_i not in seen_ch:
                    s["insert_gap_before"] = 3.0
                seen_ch.add(ch_i)

            # Cap Wan 2.2 hero animations to at most 8 evenly spaced shots (~35% ZeroGPU savings)
            wan_indices = [i for i, s in enumerate(segs) if s.get("animate") == "wan22"]
            if len(wan_indices) > 8:
                step = len(wan_indices) / 8.0
                keep = {wan_indices[int(j * step)] for j in range(8)}
                for i, s in enumerate(segs):
                    s["animate"] = "wan22" if i in keep else "diorama"
            elif not wan_indices:
                step = len(segs) / 8.0
                keep = {min(len(segs) - 1, int(j * step)) for j in range(8)}
                for i, s in enumerate(segs):
                    s["animate"] = "wan22" if i in keep else "diorama"
            else:
                for i, s in enumerate(segs):
                    s["animate"] = "wan22" if s.get("animate") == "wan22" else "diorama"

        data["title"] = title
        data.setdefault("mood", "dark_dread")
        data.setdefault("voice", "en-US-ChristopherNeural")
        data.setdefault("rate", "-9%" if is_short else "-10%")
        data.setdefault("pitch", "-4Hz")
        data.setdefault("end_kicker", f"CASE FILE #{case_num:03d}  •  ARCHIVE")
        data.setdefault("end_title", "THE CLAY DOSSIER")
        data.setdefault("end_footer", "TRUE CASES  •  12 FPS STOP MOTION")
        data.setdefault("subtitle", f"CASE FILE #{case_num:03d}  •  RAW STOP MOTION")
        logger.info("Storyboard READY [%s/%s]: %d scenes, %d words", mode.upper(), title, len(segs), word_count)
        return data

    raise RuntimeError(
        f"Gemini failed to generate a valid {mode} storyboard for '{title}' after all retries/keys; "
        "aborting before ZeroGPU to prevent mismatched upload."
    )
