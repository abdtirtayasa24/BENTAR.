# HyperFrames production contract
Read the installed HyperFrames authoring/animation and CLI skills first. This companion is a brand layer, not a fork of the framework. Official starting points: https://hyperframes.heygen.com/quickstart and https://github.com/heygen-com/hyperframes ; example visual identity gate: https://github.com/openai/plugins/blob/main/plugins/hyperframes/skills/hyperframes/SKILL.md . Confirm current version and CLI help; command availability varies.

## Episode workflow
1. Parse brief. Choose series and a single narrative thesis. Research factual claims with citations and dates; distinguish fact/inference/opinion. Write conversational narration, short on-screen text, and optional cast dialogue. Use `examples/brief.md` for the shape. If user only supplies topic, proceed with defaults and record assumptions (Indonesian, portrait, 45s approximate, one or two characters).
2. Plan a beat sheet (for the cinematic profile also block the shots in [ANIMATION_2_5D.md](ANIMATION_2_5D.md)): scene ID, start/duration in seconds, VO, caption chunks, text, characters/expressions, visual, transition, source IDs, and tentative sound cues per [AUDIO.md](../AUDIO.md). Generate, validate and listen to approved speech per [VOICE.md](../VOICE.md) before locking timing; use its measured turns, reviewed captions and mouth data. Lock the cinematic `shots.json` after measured narration where applicable. Keep all episodes under `episodes/<slug>/` or in the user's requested output folder; copy canonical assets without editing original library.
3. Use installed HyperFrames skill to initialize project and author HTML/CSS/SVG. Copy `BRAND.md` and `DESIGN.md` to the episode composition project and copy selected canonical SVGs to episode assets. [Mount the permanent credit](#mount-the-permanent-credit) before designing scenes or captions. Never overwrite workspace root or installed skill assets. Load fonts locally. Construct the full-bleed hero state before adding animation. Use the full canvas; inset only elements that need protection from captions, the badge or player UI. Block a story-bearing use for the lower third in each beat, including the opener and end card, per `DESIGN.md`. Use flex/grid where useful; position absolutely for deliberately layered art.
4. Inline canonical SVGs only where layer animation is needed. For cinematic shots, mount the registered wrappers into the layered stage and give the camera and rig their own channels. Keep captions and credit out of that world. Scope DOM instances. Use unique composition/clip IDs; explicit timing attributes/tracks as required by installed version. Root composition has explicit dimensions. Register paused seekable GSAP timeline per composition, e.g. `window.__timelines = window.__timelines || {}; window.__timelines[compositionId] = tl;`. No autonomous CSS animations, intervals, timeouts, Math.random(), Date.now(), or requestAnimationFrame for authored motion. Use fixed random seed if procedural layout is needed and calculate before timeline construction. Do not let effects drift between seeks.
5. Build from the stable shot layout; transitions and exits must respect clip boundaries. Use v1 timing for legacy motion, or the cinematic blocking/action contract for an explicitly selected 2.5D project. For character blink animate pupils only for TIR; others eyes layer. Use svgOrigin or a deliberate transformOrigin. Use actual voice duration and captions. Follow `VOICE.md` and `SKILL.md` if approved speech is blocked.
6. Lock the cue sheet to measured dialogue and visual events, then add and mix BGM/SFX for full episodes per [AUDIO.md](../AUDIO.md#voice-first-execution). Retiming requires reviewing cue placements, visual timing and the root/credit lifetime together.
7. Run the static brand validator before render. Use the installed HyperFrames CLI for check, snapshots, preview and render; follow that skill's launcher and current syntax. Check hero states and caption extremes, then [inspect the encoded export](#qa-acceptance-checklist). Cinematic projects also require shot/rig validation and recorded seek and visual checks per the cinematic reference. Fix issues and repeat checks. Report command results and limitations; do not claim checks passed if not run.
8. Deliver the episode folder, source files, brief/beat sheet, source notes, render QA and the applicable sound-design artifacts per [AUDIO.md](../AUDIO.md#quality-gate-and-delivery). Cinematic handoff includes `shots.json`, rig version and approval evidence; a preview render does not authorize production. Deliver a final MP4 only after the applicable voice and audio gates and mandatory credit frame review pass. Keep canonical assets unchanged. Disclose any permitted font fallbacks outside the credit; no author-credit or canonical voice fallbacks.

## Mount the permanent credit

1. Copy `assets/tokens.css`, `components/credit.css`, `assets/fonts/space-grotesk-latin.woff2` and `assets/fonts/OFL-Space-Grotesk.txt` to the same relative paths in the episode HyperFrames project. Add both stylesheets to the root `index.html` `<head>`, tokens first:

   ```html
   <link rel="stylesheet" href="assets/tokens.css">
   <link rel="stylesheet" href="components/credit.css">
   ```

2. Paste the contents of `components/credit.html` as the last direct child of the root (`id="root"`, `data-composition-id`, explicit dimensions, start 0 and duration). Do not put the fragment in a `<template>` or load it by script. Replace `__ROOT_DURATION__` with the root's exact numeric `data-duration`, and `__GRAPHICS_TRACK__` with a free graphics lane. When the root is retimed, update both durations together. HyperFrames shows a `.clip` in `[data-start, data-start + data-duration)`, which covers the last encoded frame without an extra tail. The credit has no timeline of its own and is not a target on the root or scene timelines.
3. Use a canvas-sized, positioned root with an isolated stacking context (`isolation: isolate`); keep every other root layer below the credit (`z-index: 10000`). The full-frame credit host is transparent and non-interactive; only the badge is opaque. Scope scene transforms, cuts, fades and transition effects below the credit. If a renderer-level effect affects the entire output or covers the credit, change the effect; do not ship it. Do not override the credit CSS or tokens. For another canvas size, set a positive `--bentar-credit-top` in pixels on the root's `style`; horizontal centering does not change. Review the badge with the target player UI.
4. At 1080×1920 the badge is centered at x=540, with its top at y=48. Leave 24 px of foreground clearance around the badge itself, including on end cards. Do not reserve a full-width strip for it. Keep captions clear of platform overlays. Check that Space Grotesk is loaded and the badge is legible at phone size, including with the target app's overlays.
5. From the workspace root, run `python .agents/skills/bentar/scripts/check_brand.py episodes/<slug>` (or pass the exact `index.html`). It verifies the canonical kit, local styles/font, direct root inclusion, literal credit, default placement tokens or explicit alternate top offset, and the declared lifetime. It does not execute styles or scripts or prove composited visibility; the final frame review is mandatory.

## GSAP motion pattern (illustrative snippet, not a standalone composition)
```js
const tl = gsap.timeline({paused: true});
const compositionId = 'bentar-episode'; // must match root composition
const actor = document.querySelector('[data-actor="nol"]');
tl.from(actor, {y: 42, opacity: 0, duration: .34, ease: 'power3.out'}, .2);
const eyes = actor.querySelector('[id$="nol-eyes"]');
tl.to(eyes, {scaleY: .08, transformOrigin: '50% 50%', duration: .08, ease: 'power1.in'}, 1.25);
tl.to(eyes, {scaleY: 1, duration: .08, ease: 'power1.out'}, 1.33);
window.__timelines = window.__timelines || {};
window.__timelines[compositionId] = tl;
```
Adjust selectors if renamed; for SVG eye transforms use GSAP SVG support and verify seek frames. Add explicit composition duration and clip attributes per installed skill; this snippet is deliberately not a complete HyperFrames project.

## Scene patterns
- Hook: large 2–6 word question, one character or object, hard cut. 0–3s.
- Dialogue: two actors, alternating emphasis, speech captions not speech bubbles full of text. Use consistent screen direction.
- Mechanism: one central flow/diagram, reveal 1–3 elements in causal order. Prefer directly animated SVG lines over static screenshot.
- Data reveal: unit + timeframe first; axes, comparison, highlight. Animate values from zero only when truthful and meaningful; display exact final value. No chart as background decoration.
- Contradiction: split two assumptions using a vertical ink divider or error stamp. RUSUH may enter for one line, then leave.
- Reflection: ink stage, paper backing shape behind actor, minimal text, 0.5s hold. KOMA slowly floats; no excess motion.
- End card: canonical BENTAR. wordmark, 1–3s, no compulsory follow/subscribe. Keep it separate from the permanent credit.

## Optional GSAP logo reveal

Use `components/logo-reveal.js` only on a scene logo image, such as `<img data-bentar-logo-reveal src="assets/brand/wordmark.svg" alt="BENTAR.">`. Place it inside that scene's timed clip. Copy the helper into the scene's script and call `addBentarLogoReveal(tl, logoImage, startSeconds)` before timeline registration, with enough time in the clip for its 0.32 s wipe and a readable hold. The image stays revealed until the scene cuts; the attribution remains unchanged. Do not create a separate playing timeline for the reveal.

## QA acceptance checklist
- Static `check_brand.py` and HyperFrames checks pass; canonical character hashes and speaking roles are unchanged. Correct dimensions, frame rate and duration. No essential content under platform overlays and no accidental clipping or overlap. Intentional edge bleed is expected.
- Each frame seek deterministic, unique IDs, no browser console errors, no missing assets/fonts. No unlicensed external media. Captions synchronized and readable, charts truthful and sources logged. Complete and record the applicable encoded audio checks in [AUDIO.md](../AUDIO.md#quality-gate-and-delivery).
- Before render, review HyperFrames snapshots for the credit at frame 0, the midpoint, the end card and on both sides of every cut; sample inside each transition, too.
- Review the first frame, every settled beat and the end card at phone size with captions hidden. The main visual should use the full frame and the lower third should visibly advance the beat. If that area is mostly backdrop or filler, reframe before rendering.
- After render, inspect the actual MP4 (not just browser snapshots). Use a frame-step player or extract stills from the encoded MP4 with FFmpeg, e.g. `ffmpeg -i final.mp4 -vf "select=eq(n\,FRAME_INDEX)" -frames:v 1 qa-frame.png` (substitute the zero-based frame index). Check the first and last encoded frames, at least one middle and end-card frame, and frames immediately before, inside and after each transition (both sides of a hard cut). Compare exact copy, position, color contrast, unobstructed visibility and no motion at all samples. Watch the full export at phone size for intermittent loss and caption collisions.
- Record frame numbers or timecodes and outcomes in episode QA notes. Block delivery on any credit failure or if encoded-frame review could not be performed. Do not report a render if none was created.
