# Character bible v1.0
Canonical art: `assets/characters/*.svg`, transparent PNG companions 640x800. Use the SVG for animation; use PNG only for whole-body motion or fallback. `assets/cast-lineup.png` is the verified visual lineup. `assets/concept/cast-concept.png` is exploratory generated art; its slight visual differences are not canon. Each character is fictional and is not a photographic likeness of Abdul.

| ID | Name / function | Invariants | Personality / weakness | Dialogue |
|---|---|---|---|---|
| tir | TIR / Analyst & host | human, swept black angular hair, two circular glasses, warm skin, charcoal hoodie with lime collar & cords, black trousers, paper sneakers | connects dots, ambitious and skeptical; can overfit and overthink | “Bentar, kita breakdown dulu.” |
| nol | NOL / Logic | rounded paper square, black visor, two cyan rectangular eyes, single cyan antenna, short arms/legs, simple mouth | precise, blunt, checks claims; can ignore context | “Datanya mana?” |
| koma | KOMA / Question | violet comma with tail curling down-left, two oval eyes, two floating oval hands, no legs, separate oval shadow | curious, empathetic, existential; can get stuck in ambiguity | “Tapi... kenapa?” |
| rusuh | RUSUH / Chaos | coral jagged starburst, two dark oval eyes, angled brows, broad paper grin, dark stick limbs and shoes | witty, impulsive, challenges conventions; can derail | “Lah, terus ngapain ribet?” |

## Acting and voice
TIR: medium conversational pace, dry and self-aware. NOL: concise measured delivery, deadpan, no robotic voice filter required. KOMA: gentler pace, 0.3–0.6s thoughtful pauses. RUSUH: quicker clipped rhythm, playful, never shrill or cruel. Use original/licensed synthetic voices; record persistent voice IDs in a local episode config if chosen. No voices are prescribed or included. Catchphrases are optional; don't repeat them as mandatory gags. Character conflict is about the claim, not personal insults. No character should win all the time.

## Rig contract
Every SVG has a 320x400 viewBox and uniquely prefixed named `<g>` layers. Read `characters.json` before scripting. Inline SVG for internal layer animation; external `<img src>` cannot expose those layers to the parent document. If using multiple instances in one HTML DOM, prefix all IDs and update selectors (and internal references if added), or scope each instance in its own document. Do not use global selectors like `#eyes`. Preserve original paths and fills; use wrapper groups and local transforms. Body and face groups are siblings in the supplied SVGs: move the entire root for a head/body bob unless you explicitly group the dependent facial layers together. The KOMA shadow is inside root; float body/eyes/brows/mouth/hands together while leaving shadow in place. TIR glasses must stay fixed when blinking; animate `tir-pupils` instead of `tir-eyes`.

### Expression recipes (not separate drawings)
- Neutral: default SVG; reset transforms before next beat.
- TIR: skeptical = brow rotation 5–8°, pupils shift 2–4 viewBox units; think = head+face wrapper tilt -5°, one hand near chin if rigged; surprised = pupils scale 1.15, temporary O mouth path inside mouth group. Never warp glasses.
- NOL: blink by scaling eyes Y to 0.08 for 0.08s then returning over 0.08s; calculating = antenna pulse 1.10, alternate eyes opacity only once; skeptical = eye height 60%; use minimal movement, keep rectangular geometry.
- KOMA: thought = body assembly drifts 8–14 units up over 0.55s then down; question = tilt 6°, one floating hand rises 10 units, mouth O unchanged; sad = brows tilt and use temporary downturned mouth inside mouth group. Shadow stays anchored.
- RUSUH: excited = whole root scales to 1.08 then 1.0, 0.28s, arm punch; shock = eye scale 1.15, O mouth; skeptical = brows flatten slightly. One elastic overshoot per punch. Do not alter star silhouette or number of limbs.
- Simple speech: mouth group can toggle between neutral and a small open ellipse/path, using a deterministic sequence aligned to voice chunks. This is stylized talk, not phoneme-accurate lip sync. For exact lip sync, extend a versioned rig with validated mouth shapes; never change identity.

## Relative scale and screen grammar
TIR anchor width 460, NOL 320, KOMA 330, RUSUH 340 at 1080px portrait. These are staging defaults, not biology. Standard dialogue: TIR left, partner right, flip whole instance only when needed, no text baked into character. A speaker gets a slight 1.04 pop or eye turn; a listener stays still or blinks. One reaction per idea. Use max two characters ordinarily; solitary KOMA is effective for reflective topics. Use RUSUH only when the joke advances the point. Data diagrams may appear with no characters.
