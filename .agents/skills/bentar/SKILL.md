---
name: bentar
description: Create consistent BENTAR. editorial motion videos from a short topic or brief using HyperFrames; use fixed recurring characters TIR, NOL, KOMA and RUSUH, brand tokens, Indonesian narration and deterministic motion. Trigger when asked for a BENTAR. episode, storyboard, motion graphic, recurring character, or branded video.
---
# BENTAR. motion companion skill
This folder is a standalone creative companion to the separately installed HyperFrames skill, not a renderer. Resolve all bundled reference paths from this SKILL.md's directory. This skill is installed at `.agents/skills/bentar/`. Run commands from the project root (the directory containing `.agents/`) using the paths shown below. Do not change into the skill directory for generation. If installed in a different location, substitute the actual absolute script path while keeping the working directory at the episode workspace. Workspace `.env` and `.cache/bentar/gemini/` are separate from canonical skill assets. Relative CLI input/output paths resolve against the invocation working directory.

## Runtime entrypoint
Invoke in Pi with `/skill:bentar <brief>`. If no brief is provided, ask for the episode topic. Treat text after the slash command as the user brief. Never create an episode inside `.agents/skills/bentar/`. Keep output under workspace `episodes/<slug>/` unless the user explicitly chooses another destination. Do not install external tools or change the voice registry without authorization.

## Required read order
1. `BRAND.md` (canonical identity and mandatory attribution), then `DESIGN.md` (visual identity gate).
2. `tokens.json` and `characters.json` (machine-readable constants and asset identity).
3. `references/CHARACTERS.md` (identity and rig contract), `references/MOTION.md` (production and QA). For an explicitly requested 2.5D project, then read `references/ANIMATION_2_5D.md`, `rigs.v2.json` and `schemas/shots.schema.json`.
4. `VOICE.md` (speech, approvals and measured timing).
5. `AUDIO.md` (canonical non-speech audio, final mixing and audio QA).
6. `voices.json`, `schemas/dialogue.schema.json` and `examples/dialogue.json` (voice registry and dialogue contract).
7. Installed HyperFrames skill and relevant subskills for CLI/animation/captions/audio, including `media-use` for full episodes. If unavailable, provide storyboard and source only if appropriate, explain missing renderer, and offer installation instructions from current official docs. Never fabricate a render.
8. `examples/brief.md` for brief and beat schema. Inspect `assets/cast-lineup.png` if image vision available; use the canonical SVG files whether or not vision is available.

## Execution rules
- Accept a one-line topic; infer series, portrait, approximately 45 seconds and Indonesian conversational VO unless overridden; record assumptions in episode notes. Do not ask for creative details unnecessarily. Clarify only essential uncertainty or permission for costly/irreversible external actions.
- Plan factual sourcing, hook, storyboard, narration, timing, then build with installed HyperFrames skill. Use local canonical art, inline SVG for layered acting and local tokens. Default to legacy v1. For an explicit 2.5D request, use the owner-approved front-view rig revision and its non-destructive rig factory; follow the cinematic workflow and do not promote a new revision based on passing checks alone. Do not use external image generation to redraw characters. Additional illustrations may be generated only if requested/available and consistent with style; otherwise use procedural vector shapes.
- Compose full-bleed on the entire canvas per `DESIGN.md`: the first frame, every settled beat and the end card must use the lower third for story-bearing content, not just decoration or captions. Put essential information clear of platform overlays without shrinking the entire composition into the safe area.
- Brand authority is this skill; technical renderer authority is installed HyperFrames. Apply current CLI command syntax. If user requests only a storyboard or guidelines, stop there; don't render unwanted media.
- Preserve original library, create new episode folder, perform QA, report real outputs and limitations. No fabricated claims, sources, metrics or render statuses. For factual topics verify with appropriate sources. Follow user brief when explicitly overridden and log exceptions.
- User-facing result: episode title, series, actual duration, cast, source/project path, render path if created and cleared for delivery, branding/voice/audio QA results, and unresolved assumptions. Include the audio artifacts and report specified in [AUDIO.md](AUDIO.md#quality-gate-and-delivery). For cinematic work include the shot plan, rig version, seek/acting/depth evidence and approval status; do not deliver preview-only rigs as production.

## Mandatory branding and delivery gate
- Use the canonical brand assets from `assets/brand/` when a logo or wordmark is shown. In every generated video, including silent video, mount `components/credit.html` with `components/credit.css`, `assets/tokens.css` and the bundled local Space Grotesk font per `references/MOTION.md`. Keep `BENTAR. by abdtirtayasa24` static at the canvas's top center (`top: 48px`, center x=540 for 1080×1920).
- Mount once at the HyperFrames root, above all scene content, with start 0 and duration equal to the final root duration. Do not target the credit with any animation, transition, mask or fade. A logo reveal is optional and can target only scene logo artwork.
- Run `python .agents/skills/bentar/scripts/check_brand.py episodes/<slug>` (or pass the composition's `index.html`) before rendering and after timing/layout edits. Inspect the encoded output's first, middle, transition and final/end-card frames per `references/MOTION.md`. Never deliver an MP4 with a missing, hidden, animated, displaced or unverified credit. If rendering or checking is blocked, deliver source only and report the blocker.

## Mandatory voice-first execution
- Use one owner-approved registry for each production take. Direct Gemini (`voices.json`: Fenrir, Charon, Sulafat, Puck) is the default. `--openrouter` and `--openrouter-fallback` use `OPENROUTER_TTS_MODEL` from the shell or workspace `.env`: free HeyGen by default (approved Bram, Weston, Nadine, Gareth), or paid `google/gemini-3.8-flash-tts` (reuses the Gemini settings; the full cast is separately approved in this workspace, as documented in `VOICE.md`). Use the actual provider and model's listening references; see workspace `voice-references/approval.md`. Do not change approved settings or references without authorization from Abdul F. Tirtayasa. Never mix providers in a take or substitute an unapproved voice.
- If speech is requested or implied, create `episodes/<slug>/dialogue.json` and dry-run `python .agents/skills/bentar/scripts/generate_speech.py --dialogue episodes/<slug>/dialogue.json --output episodes/<slug>/audio --dry-run`, adding the selected provider flag if requested. Default max 12 outbound calls including retries. Generate real audio using the same command without dry-run only with the configured provider key and an appropriate budget. This applies to fallback too: never incur paid API usage without explicit authorization. Do not expose secrets. See `VOICE.md` for quota rules.
- If explicitly requested with HeyGen selected, use `--openrouter-preview VOICE_MAP` for a separate audition. Supplying a voice map to `--openrouter-fallback` also produces only a preview if fallback is used. Neither custom-map mode grants voice approval.
- Validate using `python .agents/skills/bentar/scripts/check_voice.py episodes/<slug>/audio`, listen, then align scenes to `audio/timeline.json`, captions to reviewed `audio/captions.json` and mouth movement to `audio/mouth.json`. Use the combined WAV as the sole speech source, mounted directly or included once in the master per `AUDIO.md`. Never deliver mock tones as speech or silently swap voices; if key/quota is unavailable, retain dialogue and source, report blocker.
- Report estimated sub-turn caption alignment if not corrected, voice approvals, requests/cache, actual duration and blockers.

## Default full-episode sound workflow
- Plan sound design, a music bed and selected SFX in the storyboard. After approved speech establishes timing, source or create the cues, compose and mix them, then verify the encoded audio under [AUDIO.md](AUDIO.md). Follow its acquisition, cost and fallback rules and respect explicit scope exclusions.
- Render with the installed HyperFrames skill. Final MP4 delivery requires the applicable voice, audio, HyperFrames and brand gates; follow `AUDIO.md` for incomplete audio QA and keep the stricter voice and credit gates in force.

## Series-specific guidelines
When a production request contains an episode title matching `NGOMONGIN <PROGRAMMING LANGUAGE>`, read and follow `references/series/NGOMONGIN.md` before starting production.
The NGOMONGIN guideline supplements all existing BENTAR. production requirements. The agent must autonomously research, fact-check, develop, and produce the episode without requiring the user to provide roast material.

When the requested series or episode title is `NGANTOR` or `NGANTOR <OFFICE SITUATION>` (case-insensitive), read and follow [references/series/NGANTOR.md](references/series/NGANTOR.md) before planning. Choose a fresh situation if omitted. Develop and produce a complete office skit with fluid, pose-to-pose cartoon acting unless the user requests a narrower deliverable. Keep the default v1 rigs unless 2.5D is explicitly requested.
