"""Cardboard Cosmos — Immutable character/set storyboards for Cozy Sci-Fi & Cosmic Parables."""
from __future__ import annotations

import json
import os
from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Immutable Character & Set Consistency Sheets
# ---------------------------------------------------------------------------

CHAR_ELENA = (
    "young woman named Elena sculpted in matte warm clay, dark brown hair tied in a messy top bun, "
    "expressive round eyebrows, wearing a worn cream ribbed polymer-clay spacesuit with a brass neck ring "
    "and a small stitched red patch on her left shoulder, helmet off inside capsule"
)
SET_COCKPIT = (
    "tiny cozy space capsule interior handmade from corrugated brown cardboard walls taped with beige masking tape, "
    "crinkled aluminum foil instrument panel, painted paper analog dials, copper wire coils, glowing red indicator bulbs, "
    "and a thick bolted round porthole window looking into dark velvet starry space"
)
SET_TOWN = (
    "cozy miniature hillside town diorama handmade from folded brown corrugated cardboard houses, stone arches, "
    "tiny arched bridges over a dark cellophane river, warm glowing amber paper windows, fluffy cotton clouds hung by thin threads"
)

CHAR_ARTHUR = (
    "elderly lighthouse keeper named Arthur sculpted in matte clay, thick white wool beard, rosy cheeks, kind tired eyes, "
    "wearing a dark navy knitted felt turtleneck sweater and holding a tiny glowing brass oil lantern"
)
SET_LIGHTHOUSE = (
    "crooked miniature lighthouse built from stacked painted cardboard rings and weathered tin railing, "
    "perched on a floating cratered polymer-clay asteroid drifting in velvet midnight space with cotton nebula dust"
)

CHAR_THEO = (
    "gentle middle-aged watchmaker named Theo sculpted in matte clay, tousled grey-brown hair, tiny round brass wire glasses, "
    "wearing a stitched brown leather apron over a rolled-sleeve cream cotton shirt"
)
SET_WORKSHOP = (
    "cozy cluttered miniature watchmaker workshop crafted from cardboard shelves, tin gears, tiny wooden workbenches, "
    "brass tweezers, magnifying lamps, and rows of tiny glowing glass vials filled with golden amber light"
)


# ---------------------------------------------------------------------------
# Flagship Short (9:16, ~52s, 8 tightly synced shots, 100% Wan 2.2 animated)
# ---------------------------------------------------------------------------

SHORT_SIGNAL_ZERO: Dict[str, Any] = {
    "id": "short_signal_zero",
    "title": "Signal Zero",
    "subtitle": "CARDBOARD COSMOS  •  12 FPS STOP MOTION",
    "mood": "cosmic",
    "voice": "en-US-BrianMultilingualNeural",
    "rate": "-6%",
    "pitch": "+0Hz",
    "segments": [
        {
            "id": "sh01",
            "text": "High above a cardboard sky, at three fourteen in the morning, a tiny red light blinked awake inside Elena's capsule.",
            "pause_before": 0.25,
            "pause_after": 0.35,
            "sfx": "alarm_pulse",
            "sfx_offset": 0.55,
            "light_fx": "red_alarm_pulse",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                f"Medium shot, {CHAR_ELENA} seated in a taped cardboard pilot chair inside {SET_COCKPIT}, "
                "looking down at a blinking glowing red glass alarm button on the foil console"
            ),
            "motion_prompt": "Elena gently shifts her head toward the blinking red light, subtle chest breathing, tiny red console bulb blinking steadily",
        },
        {
            "id": "sh02",
            "text": "Through the bolted porthole, she saw the impossible. A storm of fire and glowing cotton was racing straight toward Earth.",
            "pause_before": 0.12,
            "pause_after": 0.38,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                f"Side over-shoulder shot inside {SET_COCKPIT}, {CHAR_ELENA} leaning close to the round bolted porthole window, "
                "outside floats a swirling orange solar storm made of backlit glowing cotton wool rushing toward a tiny clay Earth suspended on a thin wire"
            ),
            "motion_prompt": "swirling orange glowing cotton solar storm slowly drifting toward the tiny spinning clay Earth, Elena leaning closer in awe",
        },
        {
            "id": "sh03",
            "text": "One strike would fry every wire down below. There was only one way to spare them.",
            "pause_before": 0.10,
            "pause_after": 0.32,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                f"Tight macro close-up portrait of {CHAR_ELENA} inside {SET_COCKPIT}, "
                "amber orange light from the solar storm reflecting softly across her sculpted clay cheek and wide determined eyes"
            ),
            "motion_prompt": "subtle determined blink and tiny inhale, soft flickering amber light reflecting across Elena's sculpted clay face",
        },
        {
            "id": "sh04",
            "text": "Without hesitating, Elena pulled the painted red lever and turned off the world.",
            "pause_before": 0.10,
            "pause_after": 0.45,
            "sfx": "lever_clunk",
            "sfx_offset": 1.75,
            "light_fx": "red_alarm_pulse",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Macro close-up of a worn cream ribbed polymer-clay spacesuit glove gripping a chipped painted red wooden emergency lever "
                "mounted on corrugated cardboard and crinkled aluminum foil console next to green and red glass indicator bulbs"
            ),
            "motion_prompt": "the clay gloved hand firmly pulls the red wooden emergency lever downward, indicator bulb shifts dimmer",
        },
        {
            "id": "sh05",
            "text": "Street by street, bridge by bridge, the whole miniature city surrendered to the dark.",
            "pause_before": 0.15,
            "pause_after": 0.50,
            "sfx": "power_down",
            "sfx_offset": 0.35,
            "light_fx": "blackout_cascade",
            "cam_mode": "pull_out",
            "animate": "wan22",
            "prompt": (
                f"Wide establishing shot of {SET_TOWN}, hundreds of warm amber glowing windows shining brightly "
                "under a deep midnight velvet sky dotted with tiny silver pinprick stars"
            ),
            "motion_prompt": "slow subtle camera drift across the miniature cardboard hillside town while tiny clouds gently sway on threads",
        },
        {
            "id": "sh06",
            "text": "Above the quiet rooftops, the storm broke harmlessly into ribbons of green cellophane.",
            "pause_before": 0.12,
            "pause_after": 0.45,
            "light_fx": "aurora_shimmer",
            "cam_mode": "tilt_up",
            "animate": "wan22",
            "prompt": (
                "Low-angle nocturnal shot looking up past darkened corrugated cardboard rooftops and tiny chimneys "
                "toward luminous emerald green translucent cellophane aurora curtains hanging between fluffy cotton wool clouds on invisible strings"
            ),
            "motion_prompt": "translucent emerald cellophane aurora ribbons gently ripple and sway across the starry miniature sky",
        },
        {
            "id": "sh07",
            "text": "And when the sky grew still again, every tiny window remembered how to shine.",
            "pause_before": 0.12,
            "pause_after": 0.45,
            "sfx": "lights_restore",
            "sfx_offset": 0.65,
            "light_fx": "lights_restore",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                f"Wide shot of {SET_TOWN}, all warm golden amber miniature paper windows glowing cheerfully "
                "reflected in the dark cellophane river under delicate emerald aurora wisps"
            ),
            "motion_prompt": "gentle hopeful camera glide forward over the illuminated miniature cardboard town as faint aurora wisps drift above",
        },
        {
            "id": "sh08",
            "text": "Because sometimes... turning off the light is the only way to save it.",
            "pause_before": 0.28,
            "pause_after": 0.85,
            "light_fx": "warm_flicker",
            "cam_mode": "pull_out",
            "animate": "wan22",
            "prompt": (
                f"Warm medium shot of {CHAR_ELENA} leaning back peacefully inside {SET_COCKPIT}, "
                "gentle relieved smile, behind her through the round bolted porthole the tiny blue clay Earth glows serenely in dark space"
            ),
            "motion_prompt": "Elena lets out a gentle quiet sigh with a subtle warm smile, faint blue Earth turning softly behind the porthole",
        },
    ],
}


# ---------------------------------------------------------------------------
# Flagship Long Anthology (16:9, ~8.5 min, 3 chapters × 10 scenes = 30 shots)
# ---------------------------------------------------------------------------

LONG_THREE_SIGNALS: Dict[str, Any] = {
    "id": "long_three_signals",
    "title": "Three Signals From the Quiet Edge",
    "subtitle": "THREE HANDMADE STOP-MOTION PARABLES",
    "mood": "cosmic",
    "voice": "en-US-BrianMultilingualNeural",
    "rate": "-7%",
    "pitch": "+0Hz",
    "intro_card_dur": 4.5,
    "chapter_card_dur": 3.5,
    "end_card_dur": 5.0,
    "chapters": [
        {"num": "I", "title": "The Lighthouse at the Edge of Orbit"},
        {"num": "II", "title": "The Watchmaker Who Bottled Yesterday"},
        {"num": "III", "title": "Signal Zero (Extended Cut)"},
    ],
    "segments": [
        # ==================== CHAPTER I: 10 scenes ====================
        {
            "id": "c1_01", "chapter": 0, "pause_before": 0.45, "pause_after": 0.85,
            "sfx": "lighthouse_beam", "sfx_offset": 0.2,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "At the outer edge of the mapped galaxy, where ships stopped pretending they were in a hurry, "
                "stood a crooked lighthouse built from corrugated cardboard and salvaged tin. "
                "Arthur had tended its single amber beam for forty-two quiet winters."
            ),
            "prompt": f"Wide establishing shot of {SET_LIGHTHOUSE}, a warm golden rotating beam sweeping softly through midnight cotton nebula dust",
            "motion_prompt": "golden lighthouse beam slowly sweeps across velvet space, gentle floating cotton dust particles",
        },
        {
            "id": "c1_02", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_right", "animate": "diorama",
            "text": (
                "Every morning—though morning meant very little out on an asteroid—he boiled tea on a miniature brass stove "
                "and swept silver comet dust from his tiny front porch. The silence never frightened Arthur. "
                "What frightened him was being useful to no one."
            ),
            "prompt": f"Medium cozy shot outside {SET_LIGHTHOUSE}, {CHAR_ARTHUR} sweeping tiny silver sparkles off a corrugated cardboard porch beside a steaming miniature brass kettle",
        },
        {
            "id": "c1_03", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Six years earlier, navigation satellites had replaced the old amber beacons. "
                "Ships stopped requesting landing coordinates. They stopped calling to trade recipes or jokes over static. "
                "One by one, the other keepers packed their wool sweaters and drifted home."
            ),
            "prompt": f"Interior cramped cardboard room inside {SET_LIGHTHOUSE}, {CHAR_ARTHUR} sitting beneath a vintage paper star map covered with tiny red crossed-out pins and dusty brass radio dials",
        },
        {
            "id": "c1_04", "chapter": 0, "pause_before": 0.25, "pause_after": 0.90,
            "light_fx": "warm_flicker", "cam_mode": "pull_out", "animate": "wan22",
            "text": (
                "Yet Arthur never extinguished the glass lantern. "
                "Each evening he polished the curved cellophane lens until his knuckles ached, lit the wick, "
                "and murmured to the empty dark, in case somebody forgot to update their map."
            ),
            "prompt": f"Close-up warm shot in the lantern room of {SET_LIGHTHOUSE}, {CHAR_ARTHUR} gently polishing a glowing amber cellophane Fresnel lens with a soft felt cloth",
            "motion_prompt": "Arthur slowly wipes the glowing amber lantern lens with his felt cloth, soft flickering warm reflection on his white wool beard",
        },
        {
            "id": "c1_05", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "red_alarm_pulse", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Then, on a Tuesday that smelled faintly of ozone and burnt cinnamon, "
                "the dusty cardboard radio speaker hissed back to life. "
                "At first Arthur thought it was a meteor brushing the antenna. Then came a small, trembling voice."
            ),
            "prompt": f"Macro close-up of a retro handmade cardboard and copper-coil radio resting on a wooden shelf inside {SET_LIGHTHOUSE}, one tiny red glass bulb glowing brightly in the shadow",
        },
        {
            "id": "c1_06", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_left", "animate": "diorama",
            "text": (
                "The voice belonged to a weary cargo pilot whose modern satellites had blinked out in a magnetic squall. "
                "Her instruments were dead glass. Her fuel gauge kissed empty. "
                "The only thing still pointing home was a warm yellow flicker nobody was supposed to maintain anymore."
            ),
            "prompt": f"Miniature clay freighter spaceship with cracked cardboard wings drifting lost through swirling dark cotton nebula clouds toward a distant pinpoint golden light in the corner",
        },
        {
            "id": "c1_07", "chapter": 0, "pause_before": 0.25, "pause_after": 0.90,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "Arthur leaned into the tin microphone and smiled wider than he had in half a decade. "
                "Keep the crooked star on your left, he told her gently. "
                "I just put the kettle on, and my porch is swept clean."
            ),
            "prompt": f"Intimate medium close-up of {CHAR_ARTHUR} smiling warmly while holding a tiny brass and cardboard radio microphone inside {SET_LIGHTHOUSE}, amber lantern glow on his glasses and beard",
            "motion_prompt": "Arthur speaks gently into the vintage microphone with a warm reassuring nod and joyful crinkling eyes",
        },
        {
            "id": "c1_08", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "aurora_shimmer", "cam_mode": "tilt_up", "animate": "diorama",
            "text": (
                "Minutes later, tiny amber thrusters blossomed like fireflies against the cratered ridge. "
                "The freighter settled gently onto the clay asteroid, waking half the dust that had slept there for years."
            ),
            "prompt": f"Wide low-angle shot of the weathered miniature clay freighter descending gently beside {SET_LIGHTHOUSE} with soft warm cotton exhaust clouds glowing beneath its landing legs",
        },
        {
            "id": "c1_09", "chapter": 0, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_right", "animate": "diorama",
            "text": (
                "They drank peppermint tea beneath the turning beam until the storm cleared. "
                "Before she left, the pilot did not offer Arthur gold or new computers. "
                "She simply promised to tell the next lost traveler where the light still lived."
            ),
            "prompt": f"Two tiny clay figures seated side by side on the cardboard porch of {SET_LIGHTHOUSE}, {CHAR_ARTHUR} and a clay pilot in a rust-orange jacket sharing tin mugs under warm lantern light",
        },
        {
            "id": "c1_10", "chapter": 0, "pause_before": 0.30, "pause_after": 1.15,
            "sfx": "lighthouse_beam", "sfx_offset": 0.4,
            "light_fx": "warm_flicker", "cam_mode": "pull_out", "animate": "wan22",
            "text": (
                "Progress moves fast, and most old lamps get switched off to save electricity. "
                "Yet the quietest kindness is often just refusing to darken your window—for the one weary soul who still needs to find the shore."
            ),
            "prompt": f"Majestic wide pullback shot of {SET_LIGHTHOUSE} floating peacefully on its clay asteroid in velvet midnight space, warm amber lighthouse beam slicing through delicate cotton stars",
            "motion_prompt": "slow luminous lighthouse beam turning peacefully across starry midnight space, soft twinkling pinprick stars",
        },

        # ==================== CHAPTER II: 10 scenes ====================
        {
            "id": "c2_01", "chapter": 1, "insert_gap_before": 3.5, "pause_before": 0.45, "pause_after": 0.85,
            "sfx": "clock_tick", "sfx_offset": 0.2,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "In a crooked alleyway beneath a clocktower made of painted cardboard, "
                "Theo repaired things much more fragile than brass springs. "
                "He did not sell hours. He bottled the afternoons people wished they could keep."
            ),
            "prompt": f"Wide cozy establishing shot inside {SET_WORKSHOP}, {CHAR_THEO} working carefully beneath a warm hanging tungsten bulb surrounded by dozens of glowing amber glass vials on cardboard shelves",
            "motion_prompt": "Theo tilts his head gently inspecting a glowing glass vial under warm tungsten light, dust motes drifting lazily",
        },
        {
            "id": "c2_02", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_right", "animate": "diorama",
            "text": (
                "On the upper shelf sat Tuesday's rainstorm over a bakery awning. "
                "Beside it glowed the five quiet seconds before a first kiss in a borrowed coat. "
                "Every cork was stamped neatly with the year and the feeling it held."
            ),
            "prompt": f"Macro close-up panning across wooden shelves in {SET_WORKSHOP}, rows of miniature glass vials glowing warm honey-gold, soft rose, and sea-glass green with tiny handwritten paper tags sealed with wax corks",
        },
        {
            "id": "c2_03", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Customers brought him shattered heirlooms and whispered stories. "
                "When someone missed a grandmother's kitchen, Theo let them uncork a breath of sunlit thyme and humming kettles. "
                "For a brief moment, grief loosened its grip."
            ),
            "prompt": f"Medium shot inside {SET_WORKSHOP}, {CHAR_THEO} handing a softly glowing amber vial across a scarred corrugated cardboard counter to a quiet clay customer wearing a charcoal wool coat",
        },
        {
            "id": "c2_04", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "sfx": "clock_tick", "sfx_offset": 0.15,
            "light_fx": "warm_flicker", "cam_mode": "pull_out", "animate": "wan22",
            "text": (
                "But there was one bottle Theo never placed on the sales counter. "
                "It sat locked inside a tin tobacco box behind his bench—an ordinary autumn evening from eleven years ago, "
                "still trembling with laughter that belonged to someone who had left."
            ),
            "prompt": f"Close-up warm shot of {CHAR_THEO}'s sculpted clay hands carefully lifting a single intensely glowing golden glass vial from an antique painted tin box inside {SET_WORKSHOP}",
            "motion_prompt": "Theo's clay hands tenderly turn the glowing golden glass vial, warm pulsing amber light dancing across his brass glasses",
        },
        {
            "id": "c2_05", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Every midnight, once the streetlamps yawned orange through the frosted window, "
                "Theo removed the wax seal for precisely ten heartbeats. "
                "The same gentle voice filled the shop. The same joke echoed off the gears."
            ),
            "prompt": f"Atmospheric midnight shot of {SET_WORKSHOP}, {CHAR_THEO} sitting alone beside an uncorked golden vial releasing delicate swirling ribbons of glowing cotton light across his cluttered desk",
        },
        {
            "id": "c2_06", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_left", "animate": "diorama",
            "text": (
                "One frosty November night, a stranger knocked twice—a young woman holding a paper lantern with no candle left inside. "
                "She asked if Theo could spare even a drop of yesterday, because tomorrow felt far too heavy to enter alone."
            ),
            "prompt": f"Exterior shot outside the frosted arched doorway of {SET_WORKSHOP}, a weary young clay traveler in a stitched moss-green scarf holding an unlit crinkled paper lantern in gentle falling cotton snow",
        },
        {
            "id": "c2_07", "chapter": 1, "pause_before": 0.25, "pause_after": 0.90,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "Theo searched every shelf, but the warmth vials were all empty. "
                "Only the tin box remained. His thumb hovered over the cork for a long, aching breath. "
                "Then, slowly, he understood why glass was never meant to become a cage."
            ),
            "prompt": f"Tight emotional close-up portrait of {CHAR_THEO} inside {SET_WORKSHOP}, round wire glasses reflecting warm amber light from the single golden bottle held steadily before his chest",
            "motion_prompt": "Theo takes a slow courageous breath, shoulders relaxing with quiet resolve as the golden light softens",
        },
        {
            "id": "c2_08", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "aurora_shimmer", "cam_mode": "tilt_up", "animate": "diorama",
            "text": (
                "He uncorked the autumn evening and tilted it straight into her paper lantern. "
                "Golden warmth spilled outward like spilled honey, lighting not only her hands, "
                "but every forgotten corner of his own cramped room."
            ),
            "prompt": f"Magical close-up inside {SET_WORKSHOP}, luminous golden dust pouring from a tiny tilted glass bottle directly into a glowing warm crinkled paper lantern held by two clay hands",
        },
        {
            "id": "c2_09", "chapter": 1, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_right", "animate": "diorama",
            "text": (
                "When the bottle emptied, Theo did not feel poorer. "
                "For the first time in eleven winters, the morning bell on his door sounded lighter—as though the air inside the shop "
                "had finally made room for a brand new afternoon."
            ),
            "prompt": f"Warm sunrise shot inside {SET_WORKSHOP}, soft golden daylight beams filtering through the cardboard window onto empty clean wooden benches and a fresh cup of steaming tea",
        },
        {
            "id": "c2_10", "chapter": 1, "pause_before": 0.30, "pause_after": 1.15,
            "sfx": "chapter_chime", "sfx_offset": 0.6,
            "light_fx": "warm_flicker", "cam_mode": "pull_out", "animate": "wan22",
            "text": (
                "Memories are wonderful lanterns, dear traveler—so long as you carry them in your hand to light the path ahead, "
                "and never lock yourself inside the bottle."
            ),
            "prompt": f"Serene wide shot looking down the quiet miniature cardboard street at dawn as a tiny paper lantern floats warmly away past {SET_WORKSHOP}'s glowing window",
            "motion_prompt": "a tiny glowing paper lantern gently bobbing down the miniature morning street while Theo watches softly from the warm doorway",
        },

        # ==================== CHAPTER III: 10 scenes ====================
        {
            "id": "c3_01", "chapter": 2, "insert_gap_before": 3.5, "pause_before": 0.45, "pause_after": 0.85,
            "sfx": "alarm_pulse", "sfx_offset": 0.5,
            "light_fx": "red_alarm_pulse", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "High above a cardboard sky, at three fourteen in the morning, "
                "a tiny red glass bulb blinked awake inside Elena's orbital capsule. "
                "She had volunteered for the quiet shift because she liked listening to the hum of a sleeping planet."
            ),
            "prompt": f"Medium wide shot of {CHAR_ELENA} seated in a taped cardboard pilot chair inside {SET_COCKPIT}, blinking red alarm bulb reflecting on crinkled aluminum foil dials",
            "motion_prompt": "Elena turns her head slowly toward the blinking red alarm light, quiet cabin breathing motion",
        },
        {
            "id": "c3_02", "chapter": 2, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_right", "animate": "diorama",
            "text": (
                "On the little paper screens, every normal wave line suddenly spiked straight off the margin. "
                "Her coffee mug rattled gently against its masking-tape coaster. "
                "Somewhere ninety million miles away, the sun had exhaled a secret nobody was prepared to catch."
            ),
            "prompt": f"Close-up of the handmade instrument panel inside {SET_COCKPIT}, painted paper seismograph dials vibrating with sharp red ink lines beside a miniature tin coffee mug taped to the foil desk",
        },
        {
            "id": "c3_03", "chapter": 2, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Through the bolted round porthole, Elena saw the impossible. "
                "A colossal storm of amber fire and glowing cotton clouds surged silently across velvet space, "
                "racing directly toward the fragile blue marble hanging by a thread."
            ),
            "prompt": f"Side view inside {SET_COCKPIT}, {CHAR_ELENA} pressing her hand gently beside the round bolted porthole overlooking a towering glowing orange cotton solar storm heading toward a tiny clay Earth",
        },
        {
            "id": "c3_04", "chapter": 2, "pause_before": 0.25, "pause_after": 0.90,
            "light_fx": "warm_flicker", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "Every transformer, every hospital lamp, every lullaby radio down below was plugged into the same delicate web of copper wire. "
                "If the storm met them awake, the surge would burn their night out for years. "
                "Elena checked the clock. Forty seconds remained."
            ),
            "prompt": f"Tight macro portrait of {CHAR_ELENA} inside {SET_COCKPIT}, warm golden solar storm illumination reflecting across her focused polymer-clay face and dark expressive eyes",
            "motion_prompt": "determined tiny blink and subtle steady breath, warm flickering solar flare reflection sliding across Elena's cheek",
        },
        {
            "id": "c3_05", "chapter": 2, "pause_before": 0.25, "pause_after": 0.85,
            "sfx": "lever_clunk", "sfx_offset": 1.6,
            "light_fx": "red_alarm_pulse", "cam_mode": "push_in", "animate": "wan22",
            "text": (
                "Protocol demanded three committees and an hour of signatures. "
                "Elena trusted her chest instead. She closed her eyes for half a heartbeat, whispered an apology to the night-shift bakers, "
                "and pulled the painted red emergency lever down."
            ),
            "prompt": "Macro close-up of a worn cream ribbed polymer-clay spacesuit glove firmly gripping a chipped painted red wooden emergency lever on a corrugated cardboard and aluminum foil control box",
            "motion_prompt": "the clay gloved hand smoothly pulls the red wooden emergency lever downward with decisive physical weight",
        },
        {
            "id": "c3_06", "chapter": 2, "pause_before": 0.25, "pause_after": 0.95,
            "sfx": "power_down", "sfx_offset": 0.25,
            "light_fx": "blackout_cascade", "cam_mode": "pull_out", "animate": "diorama",
            "text": (
                "Across valleys and stone bridges, street by street, the miniature world exhaled and surrendered to the dark. "
                "In apartments and bakeries, people stopped speaking mid-sentence and looked up at the ceiling. "
                "For the first time in a century, nobody stared at a screen."
            ),
            "prompt": f"Wide panoramic establishing shot of {SET_TOWN}, glowing golden miniature paper windows spanning hillside streets and arched bridges over a dark cellophane river",
        },
        {
            "id": "c3_07", "chapter": 2, "pause_before": 0.25, "pause_after": 0.90,
            "light_fx": "aurora_shimmer", "cam_mode": "tilt_up", "animate": "diorama",
            "text": (
                "Then the solar wind touched the darkened sky—and instead of destruction, it sang. "
                "Translucent ribbons of emerald green cellophane rippled silently overhead, "
                "painting every cardboard rooftop and upturned face in impossible wonder."
            ),
            "prompt": "Low-angle wide shot gazing up over darkened corrugated cardboard houses and bridges as sweeping emerald green and teal translucent cellophane aurora curtains float between cotton clouds",
        },
        {
            "id": "c3_08", "chapter": 2, "pause_before": 0.25, "pause_after": 0.95,
            "sfx": "lights_restore", "sfx_offset": 0.55,
            "light_fx": "lights_restore", "cam_mode": "push_in", "animate": "diorama",
            "text": (
                "Eighteen minutes later, the magnetic tide faded softly back into the quiet. "
                "One by one, like stubborn fireflies waking after rain, every tiny paper window remembered how to shine. "
                "And down in the streets, strangers were still smiling at the sky."
            ),
            "prompt": f"Wide shot of {SET_TOWN}, warm amber glowing paper windows reflecting cheerfully across the dark cellophane river under delicate fading green aurora ribbons",
        },
        {
            "id": "c3_09", "chapter": 2, "pause_before": 0.25, "pause_after": 0.85,
            "light_fx": "warm_flicker", "cam_mode": "pan_left", "animate": "diorama",
            "text": (
                "Back in orbit, Elena taped a tiny fresh star beside the date in her logbook. "
                "The headquarters radio eventually crackled with a hundred stern questions about procedure—and one quiet thank-you from a bakery on Fifth Street."
            ),
            "prompt": f"Close-up overhead shot inside {SET_COCKPIT}, {CHAR_ELENA}'s gloved hand sticking a tiny gold foil paper star into a handmade cardboard logbook beside her brass pencil and warm lamp",
        },
        {
            "id": "c3_10", "chapter": 2, "pause_before": 0.35, "pause_after": 1.30,
            "sfx": "chapter_chime", "sfx_offset": 0.7,
            "light_fx": "warm_flicker", "cam_mode": "pull_out", "animate": "wan22",
            "text": (
                "Remember this on the nights when everything feels too loud or too fragile to bear. "
                "Sometimes, turning off the light is not how you lose the world. "
                "Sometimes... it is the only way to save it."
            ),
            "prompt": f"Peaceful closing wide shot of {CHAR_ELENA} smiling softly inside {SET_COCKPIT} as the glowing blue clay Earth hangs serenely through the round bolted porthole window in velvet space",
            "motion_prompt": "Elena relaxes softly with a peaceful smile, serene blue clay Earth gently gleaming outside the round porthole",
        },
    ],
}


CHAR_VANCE = (
    "tired male astronaut puppet named Vance sculpted in crude lumpy gray-ochre plasticine clay, "
    "stubby flat nose, heavy thumbprint cheeks, simple tiny matte black clay dot eyes (no shine, no eyelashes), "
    "messy dark gray clay hair, wearing a faded olive-cream ribbed clay flight suit with black tape shoulder patch "
    "and chunky stubby mitten hands"
)
SET_BUNKER_CAPSULE = (
    "cramped claustrophobic dark corrugated brown cardboard capsule interior with exposed fluted ribs, "
    "peeling yellowed masking tape, crinkled dull aluminum foil console desk, single harsh bare tungsten bulb, "
    "and one bolted round cardboard porthole"
)

SHORT_V2_CARDBOARD_WINDOW: Dict[str, Any] = {
    "id": "short_v2_cardboard_window",
    "title": "The Window Was Cardboard",
    "subtitle": "STATIC & CLAY  •  12 FPS STOP MOTION",
    "mood": "dark_dread",
    "voice": "en-US-BrianMultilingualNeural",
    "rate": "-6%",
    "pitch": "+0Hz",
    "segments": [
        {
            "id": "v2_01",
            "text": "For seven years, Vance watched Earth spin slowly behind his capsule window. It was the only proof he wasn't alone.",
            "pause_before": 0.30,
            "pause_after": 0.40,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                f"Medium shot inside {SET_BUNKER_CAPSULE}, {CHAR_VANCE} slumped tiredly facing away slightly toward "
                "the bolted round porthole showing a small painted blue-green clay Earth inside a dark black sky"
            ),
            "motion_prompt": "Vance slowly sits slumped watching the porthole, tiny subtle breathing motion, bare bulb softly hums",
        },
        {
            "id": "v2_02",
            "text": "Then on day two thousand five hundred and forty-one, a star peeled off the sky... and landed on his desk.",
            "pause_before": 0.14,
            "pause_after": 0.45,
            "sfx": "alarm_pulse",
            "sfx_offset": 0.35,
            "light_fx": "red_alarm_pulse",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Macro tabletop prop shot (no hands, no people) on a crinkled dull aluminum foil and dusty corrugated cardboard desk: "
                "a single curled peeling silver foil star sticker lying flat beside a rusted paperclip and a dim glowing red glass bulb"
            ),
            "motion_prompt": "the curled foil star sticker trembles slightly as the dim red console bulb pulses slowly in the dark",
        },
        {
            "id": "v2_03",
            "text": "He stared at the tiny foil sticker. Its glue was still warm from the bulb.",
            "pause_before": 0.12,
            "pause_after": 0.40,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Harsh side-lit close-up portrait (no hands) of an exhausted thin adult male astronaut puppet in his late 40s, "
                "sculpted in matte gray-ochre plasticine with furrowed brow, short neatly combed gray clay hair, large ears, "
                "weary dark recessed eyes, wearing olive-cream ribbed flight suit inside a dark corrugated brown cardboard capsule"
            ),
            "motion_prompt": "subtle frozen dread, tiny slow head tilt downward under harsh single tungsten side light",
        },
        {
            "id": "v2_04",
            "text": "So Vance gripped the bolted frame... and tore the horizon open.",
            "pause_before": 0.12,
            "pause_after": 0.42,
            "sfx": "lever_clunk",
            "sfx_offset": 1.35,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Close-up (no hands, no people) of a bolted round corrugated cardboard porthole frame ripped jaggedly open from the inside, "
                "torn black construction paper curling back as cold stark white fluorescent light spills through the gap"
            ),
            "motion_prompt": "torn black construction paper flaps slowly tremble in a cold draft while white light bleeds through the ripped cardboard",
        },
        {
            "id": "v2_05",
            "text": "There was no vacuum. No orbit. Just a black shoebox taped behind the wall, and a marble of clay on a white thread.",
            "pause_before": 0.16,
            "pause_after": 0.50,
            "sfx": "power_down",
            "sfx_offset": 0.40,
            "light_fx": "warm_flicker",
            "cam_mode": "pull_out",
            "animate": "wan22",
            "prompt": (
                "Cutaway tabletop diorama shot (no hands, no people) looking behind a torn cardboard wall: a crude black-painted cardboard shoebox "
                "lit by one bare tiny wire bulb, a single small lumpy blue-green clay marble dangling straight down from a visible white thread, "
                "peeling silver foil star stickers stuck inside the box"
            ),
            "motion_prompt": "the small lumpy clay marble suspended on the white thread gently swings back and forth inside the taped shoebox",
        },
        {
            "id": "v2_06",
            "text": "He forced the hatch he was sworn never to touch... and stepped out of the stars.",
            "pause_before": 0.14,
            "pause_after": 0.48,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Rear wide shot from behind a thin adult male plasticine astronaut puppet in his late 40s, short gray clay hair, "
                "large ears, olive-cream ribbed flight suit with backpack, NO helmet, NO antenna, standing inside a forced-open "
                "corrugated cardboard hatchway looking out into a vast dark damp gray clay subterranean warehouse with hanging dim bulbs"
            ),
            "motion_prompt": "Vance stands completely still in silhouette while a distant bare overhead tungsten bulb faintly sways",
        },
        {
            "id": "v2_07",
            "text": "He wasn't flying over a living planet. He was buried three hundred feet beneath a dead one.",
            "pause_before": 0.16,
            "pause_after": 0.55,
            "sfx": "lighthouse_beam",
            "sfx_offset": 0.30,
            "light_fx": "warm_flicker",
            "cam_mode": "pull_out",
            "animate": "wan22",
            "prompt": (
                "Haunting high-angle wide diorama of an empty silent underground gray clay bunker warehouse with neat rows of dozens of identical "
                "taped brown cardboard capsule boxes, each box having a small black shoebox taped over its side window, dim bulbs above, "
                "completely deserted, no people, no cars, no vehicles"
            ),
            "motion_prompt": "slow eerie drift pulling back across the silent rows of identical cardboard bunker capsules under dim flickering bulbs",
        },
        {
            "id": "v2_08",
            "text": "And taped beside his door, a faded note read: Subject 14. Do not tell him the surface is gone.",
            "pause_before": 0.25,
            "pause_after": 0.90,
            "sfx": "chapter_chime",
            "sfx_offset": 0.70,
            "light_fx": "warm_flicker",
            "cam_mode": "push_in",
            "animate": "wan22",
            "prompt": (
                "Dramatic macro close-up (no hands, no people) of a stained torn brown cardboard tag taped with cracked masking tape "
                "to a damp lumpy gray clay bunker wall under a dim bare bulb, bold rough hand-painted black marker number 14 on the cardboard tag"
            ),
            "motion_prompt": "slow quiet push-in toward the taped cardboard number 14 tag as shadows softly flicker from a dim overhead bulb",
        },
    ],
}


SHORT_V3_LAST_HUMAN_HOUR1: Dict[str, Any] = {
    "id": "short_v3_last_human_hour1",
    "title": "6:00 AM — The Last Man Awake",
    "end_kicker": "HOUR 1 COMPLETE",
    "end_title": 'COMMENT "HOUR 2"',
    "end_footer": "CLAY & STATIC  •  12 FPS",
    "mood": "dark_dread",
    "voice": "en-US-ChristopherNeural",
    "rate": "-13%",
    "pitch": "-4Hz",
    "end_sting_dur": 1.8,
    "hero_ref_prompt": (
        "Full upper-body portrait centered in frame of an ordinary tired adult man in his mid-30s sculpted in crude lumpy matte "
        "plasticine clay with heavy visible thumbprints, realistic adult head-to-body ratio, short messy dark brown clay hair, "
        "slight stubble, tiny matte black clay eyes with zero gloss, wearing a worn dark charcoal wool coat over a dark gray turtleneck, "
        "standing plain against a dark neutral cardboard studio wall"
    ),
    "segments": [
        {
            "id": "s01", "use_kontext": False, "foley_key": "bedroom_alarm",
            "pause_before": 0.25, "pause_after": 0.35, "light_fx": "red_alarm_pulse", "cam_mode": "push_in",
            "text": "At six in the morning... every human being on Earth vanished.",
            "prompt": "Dark bedside corrugated cardboard table with a crude matte clay digital alarm clock showing dim red 6:00 in deep morning shadow, no people, no hands",
            "motion_prompt": "dim red alarm clock digits subtly pulsing in a dark still bedroom",
        },
        {
            "id": "s02", "use_kontext": True, "foley_key": "bedsheet_silence",
            "pause_before": 0.16, "pause_after": 0.38, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "When Arthur opened his eyes, there were no sirens... no traffic... only a silence heavy enough to swallow the room.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Place him sitting stiffly on the edge of a rumpled gray felt bed staring toward dim gray cardboard curtains",
            "motion_prompt": "the clay man sits tense listening quietly, tiny slow head turn toward the window",
        },
        {
            "id": "s03", "use_kontext": False, "foley_key": "phone_void",
            "pause_before": 0.16, "pause_after": 0.34, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "His phone showed full signal. Yet somehow... not a single message waited on the screen.",
            "prompt": "Macro still-life close-up of a rough matte gray clay smartphone resting flat on a dusty corrugated cardboard table, dim pale blank glowing screen, no people, no hands",
            "motion_prompt": "dim pale phone screen gently flickers once on a dusty cardboard table",
        },
        {
            "id": "s04", "use_kontext": True, "foley_key": "hallway_door",
            "pause_before": 0.18, "pause_after": 0.38, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "He stepped into the hallway. Down the entire floor... every single door stood cracked open.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Place him standing inside a narrow dim corrugated cardboard apartment corridor lined with ajar wooden doors",
            "motion_prompt": "subtle cautious step forward down the quiet shadowy cardboard hallway",
        },
        {
            "id": "s05", "use_kontext": False, "foley_key": "empty_city_wind",
            "pause_before": 0.18, "pause_after": 0.38, "light_fx": "red_alarm_pulse", "cam_mode": "pull_out",
            "text": "Beyond the lobby, the city lay frozen beneath a blanket of gray fog.",
            "prompt": "Wide desolate miniature diorama of an empty corrugated cardboard city intersection wrapped in thick gray cotton fog, one solitary red traffic light glowing in shadow, completely deserted, no people, no cars, no vehicles",
            "motion_prompt": "thick gray cotton fog slowly drifts across the empty cardboard street under a glowing red traffic signal",
        },
        {
            "id": "s06", "use_kontext": False, "foley_key": "diner_hum",
            "pause_before": 0.16, "pause_after": 0.34, "light_fx": "warm_flicker", "cam_mode": "pan_right",
            "text": "Inside the corner diner, a fresh cup of coffee was still steaming on the counter.",
            "prompt": "Macro still-life close-up of a rustic chipped matte clay coffee mug with a faint cotton wisp of steam on a scarred corrugated cardboard diner counter beside a crumpled tiny paper napkin, no people, no hands",
            "motion_prompt": "thin wisp of steam drifts gently upward from the abandoned coffee mug",
        },
        {
            "id": "s07", "use_kontext": True, "foley_key": "street_groan",
            "pause_before": 0.18, "pause_after": 0.36, "light_fx": "warm_flicker", "cam_mode": "tilt_up",
            "text": "And that was when Arthur remembered the quiet rule of every empty city.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Place him standing alone in a misty desolate corrugated cardboard street looking up nervously at dark towering cardboard windows",
            "motion_prompt": "the clay man tilts his head upward scanning dark silent apartment windows in fog",
        },
        {
            "id": "s08", "use_kontext": False, "foley_key": "grid_spark",
            "pause_before": 0.16, "pause_after": 0.36, "light_fx": "red_alarm_pulse", "cam_mode": "push_in",
            "text": "Without human hands at the stations... a modern power grid collapses in less than four hours.",
            "prompt": "Close-up still-life diorama of a weathered miniature cardboard utility pole and dull metal power transformer wrapped in twisted copper wire sparking dimly against thick gray fog, no people, no cars",
            "motion_prompt": "faint electrical hum flicker across the dull copper wires in cold fog",
        },
        {
            "id": "s09", "use_kontext": True, "foley_key": "basement_gear",
            "pause_before": 0.18, "pause_after": 0.36, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "Before the light could fail, he retreated underground with a tin flashlight and an old battery radio.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Place him crouching inside a cluttered dark cardboard basement beside a dull tin flashlight and small vintage battery radio",
            "motion_prompt": "the clay man carefully turns slightly toward the glowing tiny battery radio dial",
        },
        {
            "id": "s10", "use_kontext": False, "foley_key": "blackout_drop",
            "pause_before": 0.22, "pause_after": 0.45, "light_fx": "blackout_cascade", "cam_mode": "pull_out",
            "text": "At nine forty-seven... the final block surrendered to darkness.",
            "prompt": "Wide aerial miniature diorama of a grim corrugated cardboard city skyline under heavy dark cotton storm clouds with scattered glowing yellow paper windows about to fail, completely deserted, no people, no cars, no vehicles",
            "motion_prompt": "slow dread pullback over the quiet cardboard skyline as heavy dark clouds roll overhead",
        },
        {
            "id": "s11", "use_kontext": True, "foley_key": "radio_crack",
            "pause_before": 0.20, "pause_after": 0.42, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "In the sudden quiet, the battery radio beside him shivered awake.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Place him sitting in near darkness lit only on one side by a faint amber glow from a small vintage cardboard radio on the floor",
            "motion_prompt": "faint amber radio light flickers across the clay man's tense face as he leans in slowly",
        },
        {
            "id": "s12", "use_kontext": False, "foley_key": "shortwave_whisper",
            "pause_before": 0.35, "pause_after": 0.45, "light_fx": "red_alarm_pulse", "cam_mode": "push_in",
            "text": "A trembling voice looped a single warning: Stay off the streets.",
            "prompt": "Extreme macro still-life close-up of a taped brown corrugated cardboard shortwave radio speaker grille with a single dim glowing red indicator bulb in deep dark shadow, no people, no hands",
            "motion_prompt": "the dim red radio bulb pulses weakly behind the dusty speaker grille in absolute darkness",
        },
        {
            "id": "s13", "use_kontext": True, "foley_key": "glass_knock",
            "pause_before": 0.28, "pause_after": 0.65, "light_fx": "red_alarm_pulse", "cam_mode": "push_in",
            "text": "Whatever took them... is still listening.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short messy dark hair, and worn charcoal wool coat. Close-up harsh red-amber side lighting showing him frozen staring sideways toward a dark cracked window behind him",
            "motion_prompt": "the clay man freezes completely still as faint red light pulses across his wide uneasy face",
        },
    ],
}


SHORT_V4_ALCATRAZ_1962: Dict[str, Any] = {
    "id": "short_v4_alcatraz_1962",
    "title": "Escape From Alcatraz (1962)",
    "end_kicker": "CASE FILE #001  •  UNSOLVED",
    "end_title": "THE CLAY DOSSIER",
    "end_footer": "TRUE CASES  •  12 FPS STOP MOTION",
    "mood": "dark_dread",
    "voice": "en-US-ChristopherNeural",
    "rate": "-9%",
    "pitch": "-4Hz",
    "end_sting_dur": 1.6,
    "hero_ref_prompt": (
        "Full upper-body portrait centered in frame of an intense 1960s adult male prison inmate in his mid-30s sculpted in crude lumpy matte "
        "plasticine clay with heavy visible thumbprints, realistic adult head-to-body ratio, short slicked-back dark brown clay hair, "
        "narrow calculating matte black clay eyes with zero gloss, wearing a faded slate-blue 1962 denim prison button-up shirt, "
        "standing plain against a dark gray concrete-clay cell wall"
    ),
    "segments": [
        {
            "id": "a01", "use_kontext": False, "foley_key": "bay_waves",
            "pause_before": 0.14, "pause_after": 0.24, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "June eleventh, nineteen sixty-two. Three men vanished from the most escape-proof prison in America.",
            "prompt": "Wide moody miniature diorama of Alcatraz prison island rock fortress built from corrugated cardboard and rough matte gray clay surrounded by dark choppy cellophane bay water and thick cotton fog with a solitary dim beacon light, no people, no cars",
            "motion_prompt": "cold cotton fog slowly drifting around the dark miniature Alcatraz prison rock fortress",
        },
        {
            "id": "a02", "use_kontext": True, "foley_key": "prison_bars",
            "pause_before": 0.10, "pause_after": 0.24, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "Their leader was Frank Morris—an inmate with an IQ above one thirty, locked inside Cell Block B.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short dark slick hair, and faded slate-blue denim prison shirt. Place him standing calmly behind dark rusty iron bars inside a cramped corrugated cardboard and gray clay jail cell under one bare tungsten bulb",
            "motion_prompt": "the clay inmate stands motionless behind iron bars with subtle slow breathing under harsh overhead tungsten light",
        },
        {
            "id": "a03", "use_kontext": False, "foley_key": "spoon_scrape",
            "pause_before": 0.10, "pause_after": 0.22, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "For six silent months, they chipped through salt-softened concrete using stolen metal spoons soldered to dime coins.",
            "prompt": "Macro still-life close-up of a weathered bent dull metal spoon resting beside crumbling matte gray clay concrete dust and a small dark metal vent hole chipped into a rough prison cell wall, no people, no hands",
            "motion_prompt": "subtle light flicker across the dull metal spoon and crumbled gray clay dust beside the chipped concrete vent",
        },
        {
            "id": "a04", "use_kontext": True, "foley_key": "guard_footsteps",
            "pause_before": 0.12, "pause_after": 0.26, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "To mask the scraping at night, Morris played his accordion during music hour while guards patrolled right past his door.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short dark slick hair, and faded slate-blue denim prison shirt. Place him crouched inside his dark concrete-clay cell glancing nervously sideways toward the shadowed iron cell bars as faint corridor light slices across his face",
            "motion_prompt": "subtle tense head glance sideways toward the faint passing corridor shadow across the clay inmate's face",
        },
        {
            "id": "a05", "use_kontext": False, "foley_key": "guard_footsteps",
            "pause_before": 0.10, "pause_after": 0.26, "light_fx": "warm_flicker", "cam_mode": "pan_right",
            "text": "Behind the bars, they left dummy heads crafted from soap, toilet paper, and real barbershop hair.",
            "prompt": "Eerie macro still-life close-up of a crude painted matte plaster-clay decoy mannequin head with tufts of dark real hair resting carefully on a rumpled gray felt prison pillow under a dim wool blanket, dark moody shadows, no living people, no hands",
            "motion_prompt": "dim tungsten bulb shadow subtly shifts over the eerie fake decoy head on the rumpled gray prison pillow",
        },
        {
            "id": "a06", "use_kontext": True, "foley_key": "raincoat_glue",
            "pause_before": 0.12, "pause_after": 0.24, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "Above the cellblock, inside a secret workshop, they glued fifty stolen raincoats into a six-by-fourteen-foot raft.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short dark slick hair, and faded slate-blue denim prison shirt. Place him kneeling inside a cramped dark utility attic surrounded by rough copper pipes and stitched dark matte olive rubberized raincoat sheets under a hanging bare bulb",
            "motion_prompt": "dim bare attic bulb sways faintly casting moving shadows across the clay man and stitched dark rubber sheets",
        },
        {
            "id": "a07", "use_kontext": True, "foley_key": "spoon_scrape",
            "pause_before": 0.12, "pause_after": 0.24, "light_fx": "warm_flicker", "cam_mode": "tilt_up",
            "text": "At nine thirty PM, they squeezed through the vents, climbed thirty feet of pipe, and disappeared onto the roof.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short dark slick hair, and faded slate-blue denim prison shirt. Medium shot from slightly below showing him pressed tight inside a narrow vertical shaft of corrugated cardboard and rusted pipes climbing upward toward dim moonlight",
            "motion_prompt": "subtle upward drift in dim moonlight past rusted vertical pipes inside the cramped gray cardboard shaft",
        },
        {
            "id": "a08", "use_kontext": False, "foley_key": "bay_waves",
            "pause_before": 0.14, "pause_after": 0.30, "light_fx": "warm_flicker", "cam_mode": "pull_out",
            "text": "At the shoreline, they pushed their handmade raft straight into the freezing fifty-four-degree tides of San Francisco Bay.",
            "prompt": "Wide desolate nighttime miniature diorama of an empty dark stitched olive rubber inflatable raft floating across black glossy cellophane waves in thick gray cotton fog with distant tiny blurred amber city lights behind, no people, no cars",
            "motion_prompt": "the small dark rubber raft bobs gently across dark midnight bay waves shrouded in drifting cotton fog",
        },
        {
            "id": "a09", "use_kontext": True, "foley_key": "prison_bars",
            "pause_before": 0.14, "pause_after": 0.28, "light_fx": "red_alarm_pulse", "cam_mode": "push_in",
            "text": "When guards discovered the decoy heads the next morning, all three inmates were already ghosts.",
            "prompt": "Keep the exact same raw hand-molded matte plasticine man from the input image with his exact face, short dark slick hair, and faded slate-blue denim prison shirt. Dramatic shadowy close-up side profile half-submerged in darkness and harsh crimson warning light glancing calmly away",
            "motion_prompt": "harsh crimson alarm light slowly pulses across the calm clay profile fading into shadow",
        },
        {
            "id": "a10", "use_kontext": False, "foley_key": "case_stamp",
            "pause_before": 0.20, "pause_after": 0.48, "light_fx": "warm_flicker", "cam_mode": "push_in",
            "text": "After seventeen years, the FBI closed the file—still unable to prove whether they drowned... or made it home.",
            "prompt": "Dramatic macro still-life close-up of a weathered worn corrugated brown cardboard case file folder tied with coarse twine resting on a dark wooden detective desk beneath a single warm tungsten lamp, completely blank unlabelled folder cover with no writing, no people, no hands",
            "motion_prompt": "slow dread push-in toward the tied weathered cardboard case file under a dim flickering desk lamp",
        },
    ],
}


def generate_story_with_gemini(mode: str = "short") -> Dict[str, Any]:
    """Generate a brand-new original TRUE HISTORICAL CASE story for The Clay Dossier via Gemini."""
    api_key = (
        os.getenv("GEMINI_API_KEY", "").strip()
        or os.getenv("GEMINI_API_KEY_1", "").strip()
        or os.getenv("GEMINI_BACKUP_KEY", "").strip()
    )
    if not api_key:
        return SHORT_V4_ALCATRAZ_1962 if mode == "short" else LONG_THREE_SIGNALS
    try:
        from google import genai
        from google.genai import types
        client = genai.Client(api_key=api_key, http_options=types.HttpOptions(api_version="v1beta", timeout=25_000))
        n_scenes = 10 if mode == "short" else 24
        prompt = (
            "You are the head writer for 'The Clay Dossier', an ADULT English documentary channel reconstructing "
            "100% REAL historical cases (impossible prison escapes, extreme real survival stories, legendary heists, unsolved disasters) "
            "in raw gritty handmade plasticine clay and corrugated cardboard at 12 FPS (tone: Fern / Lemmino).\n"
            f"Write ONE gripping, factually accurate real historical case with exactly {n_scenes} visual scenes.\n"
            "Keep prop shots explicitly free of people/hands/text/cars to prevent AI glitches.\n"
            "Return ONLY JSON matching: {\"title\":\"...\",\"mood\":\"dark_dread\",\"segments\":[{\"id\":\"s01\",\"text\":\"...\",\"prompt\":\"...\",\"motion_prompt\":\"...\",\"foley_key\":\"bay_waves\",\"light_fx\":\"warm_flicker\",\"cam_mode\":\"push_in\",\"use_kontext\":false}]}"
        )
        for model_id in ("gemini-flash-lite-latest", "gemini-flash-latest"):
            try:
                resp = client.models.generate_content(
                    model=model_id,
                    contents=prompt,
                    config=types.GenerateContentConfig(response_mime_type="application/json", temperature=0.88),
                )
                data = json.loads((resp.text or "").strip())
                if isinstance(data, dict) and data.get("segments"):
                    data.setdefault("mood", "cosmic")
                    data.setdefault("voice", "en-US-BrianMultilingualNeural")
                    return data
            except Exception:
                continue
    except Exception:
        pass
    return SHORT_SIGNAL_ZERO if mode == "short" else LONG_THREE_SIGNALS
