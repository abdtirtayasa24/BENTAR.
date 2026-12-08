# Runtime migration validation — v3.0

Current v3 checks (offline):
- PASS: 10 unit/integration tests (8 original + 2 workspace/config relocation tests), launched from workspace root.
- PASS: canonical asset integrity (all four SVG/PNG pairs and rig IDs), unchanged from v2.
- PASS: dry-run from root using relocated dialogue example, eight uncached turns, zero API calls.
- PASS: mock CLI generation from root into episodes/demo-test/audio, eight turns, 16 captions, 23.790s; integrity check with --allow-mock. No test tones included.
- PASS: archive contains hidden .agents/skills/bentar/SKILL.md with name: bentar, all bundled references and scripts, no secrets or generated episode output.
- NOT RUN: interactive Pi discovery or /skill:bentar invocation (Pi executable unavailable here), live Gemini calls, and end-to-end HyperFrames render. The directory layout and command match Pi's official skills documentation.

Decisions: root setup files are workspace infrastructure, while the full BENTAR. library resides in the skill directory. Environment and cache resolve to the containing project for project-local installations; relative CLI arguments resolve from invocation cwd. Approved voice references and episode output stay outside the skill. No changes to canonical visuals or Gemini model/voice identities. Previous v2 validation is retained as historical context.

# Validation — v2.0 (December 8, 2026)

Executed locally with Python 3.13.5, no Gemini key or live API calls.

- PASS: original canonical asset hashes, four SVG/PNG pairs, rig IDs, dimensions and color token consistency (`python scripts/check_assets.py`).
- PASS: 8 automated unit/integration tests (`python -m unittest discover -s tests -v`): request contract, bad input, cache key changes, response decoding, mock publication guard, stubbed cache reuse, request cap/429 stop, and failure atomicity.
- PASS: offline sample CLI run for `examples/dialogue.json` with `--mock`; eight turns, sixteen caption cues, 23.790 seconds of test tone audio; no API calls. `check_voice.py --allow-mock` verified sample-exact clip placements, checksums, subtitle text and mouth-envelope ranges. Test tones are not speech; no test audio included in this release.
- PASS: live-mode dry run, eight uncached turns, twelve-request cap, zero API requests.
- NOT RUN: live Gemini API authentication/synthesis; listening evaluation of Fenrir/Charon/Sulafat/Puck in Indonesian; user voice approval; HyperFrames preview, lint or render; word-level alignment or final loudness mastering. REST schema reviewed against official documentation, not against a live endpoint. These require user's API key and installed rendering environment.

Decisions: keep all v1 visual artwork unchanged; use one request per dialogue turn rather than native multi-speaker generation for measured speaker boundaries and four-character flexibility; store prebuilt IDs rather than create custom voices; use standard-library Python and zero dependencies; use RMS/peak gain staging and estimated sub-turn captions; no automatic fallback, no secret or reference WAV bundled. Default max 12 requests per invocation is an operational guardrail, not a cost cap or verification of free-tier eligibility.
