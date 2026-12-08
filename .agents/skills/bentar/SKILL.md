---
name: bentar
description: Create consistent BENTAR. editorial motion videos from a short topic or brief using HyperFrames; use fixed recurring characters TIR, NOL, KOMA and RUSUH, brand tokens, Indonesian narration and deterministic motion. Trigger when asked for a BENTAR. episode, storyboard, motion graphic, recurring character, or branded video.
---
# BENTAR. motion companion skill
This folder is a standalone creative companion to the separately installed HyperFrames skill, not a renderer. Resolve all bundled reference paths from this SKILL.md's directory. This skill is installed at `.agents/skills/bentar/`. Run commands from the project root (the directory containing `.agents/`) using the paths shown below. Do not change into the skill directory for generation. If installed in a different location, substitute the actual absolute script path while keeping the working directory at the episode workspace. Workspace `.env` and `.cache/bentar/gemini/` are separate from canonical skill assets. Relative CLI input/output paths resolve against the invocation working directory.

## Runtime entrypoint
Invoke in Pi with `/skill:bentar <brief>`. If no brief is provided, ask for the episode topic. Treat text after the slash command as the user brief. Never create an episode inside `.agents/skills/bentar/`. Keep output under workspace `episodes/<slug>/` unless the user explicitly chooses another destination. Do not install external tools or change the voice registry without authorization.

## Required read order
1. `DESIGN.md` (brand authority and visual identity gate).
2. `tokens.json` and `characters.json` (machine-readable constants and asset identity).
3. `references/CHARACTERS.md` (acting and rig contract), `references/MOTION.md` (production and QA).
4. `VOICE.md`, `voices.json`, `schemas/dialogue.schema.json` and `examples/dialogue.json` (voice identity, transcript contract and generation).
5. Installed HyperFrames skill and relevant subskills for CLI/animation/captions/audio. If unavailable, provide storyboard and source only if appropriate, explain missing renderer, and offer installation instructions from current official docs. Never fabricate a render.
6. `examples/brief.md` for brief and beat schema. Inspect `assets/cast-lineup.png` if image vision available; use the canonical SVG files whether or not vision is available.

## Execution rules
- Accept a one-line topic; infer series, portrait, approximately 45 seconds and Indonesian conversational VO unless overridden; record assumptions in episode notes. Do not ask for creative details unnecessarily. Clarify only essential uncertainty or permission for costly/irreversible external actions.
- Plan factual sourcing, hook, storyboard, narration, timing, then build with installed HyperFrames skill. Use local canonical art verbatim, inline SVG for layered acting, and local tokens. Do not use external image generation to redraw characters. Additional illustrations may be generated only if requested/available and consistent with style; otherwise use procedural vector shapes.
- Brand authority is this skill; technical renderer authority is installed HyperFrames. Apply current CLI command syntax. If user requests only a storyboard or guidelines, stop there; don't render unwanted media.
- Preserve original library, create new episode folder, perform QA, report real outputs and limitations. No fabricated claims, sources, metrics or render statuses. For factual topics verify with appropriate sources. Follow user brief when explicitly overridden and log exceptions.
- User-facing result: episode title, series, actual duration, cast, render path if created, source/project path, QA results and unresolved assumptions.

## Mandatory voice-first execution
- Use the canonical owner-approved identities in `voices.json`: TIR/v1 (Fenrir), NOL/v1 (Charon), KOMA/v1 (Sulafat), and RUSUH/v1 (Puck) on Gemini `gemini-3.8-flash-tts`. See `VOICE.md` and workspace `voice-references/approval.md` for the approval and listening references. Do not change or override the approved provider, model, IDs, identity versions, global or character styles, emotion instructions, or reference files without explicit authorization from Abdul F. Tirtayasa. If a canonical voice is unavailable, stop and report it; never substitute another voice or model.
- If audio is requested or implied, create `episodes/<slug>/dialogue.json` and dry-run `python .agents/skills/bentar/scripts/generate_speech.py --dialogue episodes/<slug>/dialogue.json --output episodes/<slug>/audio --dry-run`. Default max 12 outbound calls including retries. Generate real audio using the same command without dry-run only with the configured Gemini key and an appropriate budget. Do not expose secrets. See VOICE.md for audition/approval and quota rules.
- Validate using `python .agents/skills/bentar/scripts/check_voice.py episodes/<slug>/audio`, listen, then align scenes to `audio/timeline.json`, captions to reviewed `audio/captions.json` and mouth movement to `audio/mouth.json`. Use one combined WAV. Never deliver mock tones as speech or silently swap voices; if key/quota is unavailable, retain dialogue and source, report blocker.
- Render with installed HyperFrames skill; deliver MP4 only if actually rendered and checked. Report estimated sub-turn caption alignment if not corrected, voice approvals, requests/cache, actual duration and blockers.
