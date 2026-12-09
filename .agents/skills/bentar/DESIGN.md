# BENTAR. — Motion design system v1.0
Canonical production design. Owner: Abdul F. Tirtayasa (`abdtirtayasa24`). Not a Dolpheen brand. `BRAND.md` is the canonical identity and attribution contract; this document is the visual identity gate for every HyperFrames composition.

## Style Prompt
A witty Indonesian editorial cartoon in a technical notebook: warm paper and near-black ink, flat bold silhouettes, thick rounded contours, sharply typeset kinetic words, small technical labels, diagrams and lime punctuation. Curious rather than preachy, precise rather than corporate. Animation uses decisive cuts, snappy settles, short character reactions and deliberate moments of stillness. Contradictions are shown as visual experiments, not wallpaper. All characters are recurring actors from the fixed local SVG library; never regenerate their appearance per episode. The dark mode is an occasional stage for existential or high-tension beats, not a different brand.

## Identity and editorial scope
- Name: BENTAR. (uppercase, terminal period mandatory); author: `abdtirtayasa24`; tagline: “Emang sesederhana itu?”
- Logo: use the canonical geometric `B.` monogram or outlined `BENTAR.` wordmark with the square period. Prefer lime on ink; use the approved inverted or monochrome artwork as specified in `BRAND.md`. No added underline, gradients, bevels, mascots inside letters, or new symbols.
- Required attribution: `BENTAR. by abdtirtayasa24`, in 32 px Space Grotesk, lime brand and paper author on an ink badge. Static at the top center above all scene content, 48 px from the top in portrait. It is not part of the logo or end card.
- Content promise: expose the hidden mechanism of something interesting, show a concrete example, leave the viewer with a useful or provocative thought. Indonesian conversational VO by default (gua/lu, or gue/lo consistently per episode). English technical words allowed; explain jargon.
- DECODE: data, programming, technology, AI. WHY?: psychology, human behaviour, science. SYSTEM ERROR: contradictions and satire. REALITY CHECK: career, business, money. 03:00 AM: philosophy, consciousness and mortality. SIDE QUEST: random curiosity. These are labels, not alternate palettes or separate brands.
- Keep author, fictional characters and evidence distinct. No false quotations, manufactured statistics or proprietary employer details without authorization. Cite sources for factual claims; label inference, opinion and hypothetical examples. Do not diagnose or moralize.

## Colors
Exact sRGB values; source: `tokens.json` and `assets/tokens.css`.
| Token | Hex | Usage |
|---|---|---|
| Ink | #111418 | Outline, headline, dark canvas |
| Paper | #F3F0E7 | Primary canvas, dark-mode text |
| Lime | #C8F560 | Brand punctuation, TIR, emphasis |
| Cyan | #58DDE7 | NOL, data, measurement |
| Violet | #B39AFB | KOMA, open questions |
| Coral | #FF7759 | RUSUH, contradiction, risk |
| Charcoal | #30343A | TIR hoodie and dark panels |
| Skin | #F6BC82 | TIR only; fixed asset color |
| Muted | #777C80 | Nonessential technical marks; not small text on paper |
- Use ink text on all bright accents, paper text on ink. Use ink outlines on paper; use a paper backing shape or halo behind dark parts of characters on ink (no recoloring the original SVG). Use lime sparingly, normally one focal accent plus a character's own colors. Do not rely on color alone for chart categories; use text or pattern.
- Paper stage default; dark stage for 03:00 AM or selected reveals. One stage change per narrative beat at most. No gradient fills or large blurry glows. Optional sparse 48 px grid at 5–9% opacity; never behind small captions.

## Typography
Preferred: Space Grotesk (600/700) for editorial headlines and brand, IBM Plex Mono (400/500) for data labels and serial numbers, Inter (500/600/700) for captions/body. If keeping two families only, use Space Grotesk for both headline/body and IBM Plex Mono for labels. Fallback: Arial, sans-serif; monospace for technical tags. Space Grotesk Latin is bundled for the credit and must load locally; other fonts are not bundled. Obtain them legitimately, place local WOFF2 files in the episode project, confirm `document.fonts.ready`; avoid network dependencies during rendering. If using a fallback elsewhere, keep it consistent and disclose it; never substitute the credit font.
- 1080x1920 headline 92–136 px / 0.95–1.05 line-height; exceptional single word 160–200 px. Subhead 56–72 px; body 42–54 px; captions 46–56 px / 1.15; labels 26–32 px. Never use labels for information required to understand the episode. Scale by canvas width for other formats, adjust layout manually.
- Sentence case for narration and captions; uppercase for short series labels or punch words only. Avoid more than 3 lines of headline or 2 caption lines. Line-break manually at meaning boundaries; don't animate each letter unless a word itself is the joke.

## Frame and layout
- Default portrait 1080×1920, 30 fps, 35–65 s, MP4 H.264/AAC where supported. 16:9 and 1:1 require re-layout, not automatic crop. Compose on the full canvas, not inside an inset card or a fixed safe rectangle. Use the default social overlay guide (x=80..920, y=160..1580) for essential text, captions, faces and key diagram details when the target app is unknown. It is not a crop line or a reason to leave the margins empty. Preview in the target app when known.
- Use one primary focus per beat. Scale and anchor the subject so it uses the available width and height; let silhouettes, diagrams, props and environmental shapes reach or cross frame edges where useful. Start with 24–64 px gaps between related groups and widen only for readability or deliberate emphasis. Keep 24 px clear around the top-center badge itself, not a blank strip across the frame. Keep captions readable without reserving an unused caption band in shots that have none.
- Make the lower third carry part of the story on the first frame, in every settled beat, and on the end card. In 1080×1920 this is y=1280–1920. Extend the hero, mechanism or evidence into that zone, put a reaction or payoff there, or anchor the end-card lockup to the episode's key visual. Background color, texture, decorative art or captions alone do not count. Keep the essential part of any lower-third visual clear of platform UI; let expendable edges bleed beyond it.
- Check the frame at phone size with captions hidden: identify the main subject and what the lower third contributes. If all the narrative weight sits in the upper two-thirds, enlarge or reposition the same subject before adding anything new. Negative space should separate elements or direct attention, not persist as a default empty band.
- Hero character 420–620 px wide; supporting character 250–360 px; full cast only for special episodes. Base SVG viewBox 320x400; scale uniformly, keep aspect. A 420px-wide character has about 9px contour. Ground feet at visually aligned baseline; KOMA floats above its shadow. Max 2 speaking characters in an ordinary scene; reserve full cast for debate.
- Stroke language: 6–10px on main shapes; 3–4px for grids/arrows, rounded joins and caps; no stock UI shadows. Cards only if they express an idea, with 3–5px ink border, 16–24px corner radius or sharp editorial rectangle. A 6–10px offset ink shadow may be used on one key card only.
- Reusable graphic motifs: corner crosshairs, bracketed labels [01], lime marker underline, hand-like arrows, dot grid, number counter, split comparison, chart baseline, error stamp, question mark. Meaningful charts: show unit, timeframe, denominator, comparison baseline and source; don't truncate axes misleadingly.

## Motion language
Base timing in seconds. Reference `references/MOTION.md` and `tokens.json`.
- Signature “Bentar beat”: interrupt with 0.12s freeze, a small ink/lime question mark or underline lands over 0.25s, then show the reframed idea. Use once, optionally twice for >60s. Avoid flashing.
- Enter: 0.24–0.42s, 24–64px rise/slide, opacity from 0, `power3.out`; character small pop `back.out(1.4)` only when appropriate. Exit: 0.16–0.28s `power2.in`, 16–32px travel. Text stagger 0.04–0.07s. Hard cut when the semantic thought changes, wipe 0.24–0.36s only when the motion means something. Every movement should have a purpose.
- NOL precise/staccato, TIR restrained human gestures, KOMA buoyant, RUSUH elastic. Rest between gestures; don't run four idle loops simultaneously. Freeze camera in data-heavy scenes. Max single purposeful push per beat: 1.03–1.06 scale. Avoid spinning text, parallax overload and large shakes.
- Character blink, eye direction, mouth and limbs animate independently. Use only pre-authored SVG IDs and safe transformations; use transforms on wrappers with meaningful pivots. `references/CHARACTERS.md` and `characters.json` specify identity lock.
- Captions are synchronized to actual VO word timings when available; display 3–7 words per chunk, 1–2 lines, use lime for one key word. Caption hold generally 0.8–2.2 s, adapt to speech. Use measured turn boundaries; provisional intra-turn caption timings must be reviewed against the audio or aligned before delivery. Avoid covering faces and chart labels.
- Audio: conversational VO in front; optional original/licensed dry percussion or muted electronic texture, 12–20 dB below voice as starting mix. Soft click on data, paper tick on marker, tiny elastic pop for reactions. Do not use constant whooshes. Quiet beat for philosophical pauses. Target roughly -14 to -16 LUFS integrated and <= -1 dBTP if measured; not a delivery guarantee. No copyrighted music without rights, no cloned voice without consent.

## Episode grammar
Hook 0–3s: a contradiction or question, no long intro. Setup 3–10s: establish stakes with TIR or another appropriate character. Evidence/mechanism 10–35s: diagrams, 1–3 ideas, examples and reactions. Reframe 35–55s: counterpoint and takeaway; optional surprise from RUSUH. End 1–3s: canonical BENTAR. wordmark and one resonant question, not obligatory CTA. The permanent attribution remains visible independently of the wordmark. Adapt timing to voice; do not stretch weak material.

## What NOT to Do
- No photoreal/3D redesigns, generic corporate explainer people, gradients, glossy plastic, anime proportions, logo imitations or different mascot faces across episodes.
- No all-neon cyberpunk, animated dashboard chrome, browser-like card grids, tiny decorative text, illegible subtitles or full-screen wall of text.
- No new character names, clothing, silhouettes, eye counts, colors or swapped role without versioned author approval. Never use concept-board pixels as the production rig.
- No meaningless transitions, endless idle movement, random animation, unsynced captions, sudden volume spikes, or motion dependent on playback time rather than deterministic timeline seeking.
- No false certainty, made-up numbers, fake sources, or character dialogue presented as the real author's words unless explicitly scripted that way.

## Authority
`BRAND.md` controls brand identity, logos and mandatory attribution; `DESIGN.md` controls other aesthetics; `tokens.json` holds constants; `characters.json` and the canonical character SVGs lock the cast; `references/MOTION.md` sets production patterns. Installed HyperFrames skill controls renderer syntax, timing attributes and CLI commands. Follow it on technical mechanics while retaining the brand rules. Log user-approved editorial exceptions; the attribution is not optional. Never silently mutate the base library.

## Voice identity (v2)
`VOICE.md` and `voices.json` govern the recurring voices. Default provider: Gemini 3.8 Flash TTS, one request per dialogue turn, natural Indonesian. TIR = Fenrir; NOL = Charon; KOMA = Sulafat; RUSUH = Puck. Initial mapping is pending owner audition. Audio timing overrides estimated storyboard duration. Sub-turn caption timing is approximate until checked or aligned; amplitude mouth motion is not phoneme sync.
