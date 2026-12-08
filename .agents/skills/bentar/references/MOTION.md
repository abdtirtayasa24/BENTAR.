# HyperFrames production contract
Read the installed HyperFrames authoring/animation and CLI skills first. This companion is a brand layer, not a fork of the framework. Official starting points: https://hyperframes.heygen.com/quickstart and https://github.com/heygen-com/hyperframes ; example visual identity gate: https://github.com/openai/plugins/blob/main/plugins/hyperframes/skills/hyperframes/SKILL.md . Confirm current version and CLI help; command availability varies.

## Episode workflow
1. Parse brief. Choose series and a single narrative thesis. Research factual claims with citations and dates; distinguish fact/inference/opinion. Write conversational narration, short on-screen text, and optional cast dialogue. Use `examples/brief.md` for the shape. If user only supplies topic, proceed with defaults and record assumptions (Indonesian, portrait, 45s approximate, one or two characters).
2. Plan a beat sheet: scene ID, start/duration in seconds, VO, caption chunks, text, characters/expressions, visual, transition, source IDs. Audio duration drives timing once generated/recorded. Keep all episodes under `episodes/<slug>/` or in the user's requested output folder; copy canonical assets without editing original library.
3. Use installed HyperFrames skill to initialize project and author HTML/CSS/SVG. Copy the skill DESIGN.md to the episode HyperFrames composition root, and skill assets/tokens.css and selected SVGs to episode assets. Never overwrite workspace root or installed skill assets. Load local fonts if present. Construct visible hero-state layout before adding animation. Inset content and use flex/grid; position absolutely only for deliberately layered art. Keep scene content width/height 100% with box sizing.
4. Inline canonical SVGs only where layer animation is needed. Scope DOM instances. Use unique composition/clip IDs; explicit timing attributes/tracks as required by installed version. Root composition has explicit dimensions. Register paused seekable GSAP timeline per composition, e.g. `window.__timelines = window.__timelines || {}; window.__timelines[compositionId] = tl;`. No autonomous CSS animations, intervals, timeouts, Math.random(), Date.now(), or requestAnimationFrame for authored motion. Use fixed random seed if procedural layout is needed and calculate before timeline construction. Do not let effects drift between seeks.
5. Build entrances from static hero layout; transitions and exits must respect clip boundaries. For character blink animate pupils only for TIR; others eyes layer. Use svgOrigin or a deliberate transformOrigin. Use actual voice duration and captions. Do not create silent output unless user requests silent/motion-only or VO unavailable (disclose).
6. Use HyperFrames CLI skill or installed plugin's equivalent for lint, validate, inspect, preview and render as available. Start with `npx hyperframes --help` if uncertain. Inspect frames at each hero state, transition, first/last frame and caption extremes; preview actual rendered video and listen for sync. Fix issues and repeat checks. Report command results and remaining limitations; do not claim checks passed if not run.
7. Deliver episode folder, final MP4 if rendered, source files, brief/beat sheet, source notes, and render QA. Keep canonical assets unchanged. Record any brand exceptions and font/voice fallbacks.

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
- End card: wordmark BENTAR. + lime underline; 1–3s; no compulsory follow/subscribe.

## QA acceptance checklist
- Brand token compliance, character asset hashes unchanged, exact name and silhouette, correct speaking role.
- 1080x1920 default, 30 fps, intended duration; no overflow into right/bottom overlay reserve; no clipping or accidental overlap.
- Each frame seek deterministic, unique IDs, no browser console errors, no missing assets/fonts. No unlicensed external media.
- Captions synchronized and readable, VO intelligible, sound not clipping, charts truthful and sources logged.
- Watch at mobile size, inspect representative frames, check render result exists. Do not report a render if none created.

## Gemini voice pipeline (v2)
`VOICE.md` supersedes older generic voice instructions. Generate dialogue and the real audio package before locking scene timing. Use `timeline.json` sample-derived times and `captions.json` (sub-turn estimates need listening/alignment); optional amplitude-driven mouth tracks are in `mouth.json`. Run `python .agents/skills/bentar/scripts/check_voice.py episodes/<slug>/audio` from workspace root and listen; never render a mock-tone episode for delivery. Use a single combined WAV in HyperFrames and do not double-mix individual clips. Retiming after audio edits is mandatory. No automatic voice/model/provider fallback.
