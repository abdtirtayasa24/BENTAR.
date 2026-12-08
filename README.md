# BENTAR. — Pi Coding skill runtime v3.0

This workspace installs the complete BENTAR. creative and Gemini TTS skill at `.agents/skills/bentar/`. No Pi extension or custom slash-command registration is needed for supported Pi versions. All visual assets, voice profiles, scripts, tests, schemas and creative references live in that skill. Root files provide workspace setup only.

## Setup

Extract the archive, enter the `bentar-runtime` folder, and ensure hidden `.agents/` was retained. Python 3.11+ (or uv) is required for speech generation. Install Pi separately if necessary.

Windows PowerShell:
```powershell
Copy-Item .env.example .env
notepad .env
```
Linux/macOS:
```bash
cp .env.example .env
# Edit .env with your editor
```
Get a Gemini key at https://aistudio.google.com/apikey and set `GEMINI_API_KEY` in `.env`. Keep billing disabled if strict zero cost is required. No key is included. Existing environment variable takes precedence. Install HyperFrames separately if not installed, with the skill exposed to Pi and required renderer dependencies available:
```bash
npx skills add heygen-com/hyperframes
npx hyperframes --help
```
Follow the installed HyperFrames skill and https://hyperframes.heygen.com/quickstart for current requirements. Confirm the skill is discoverable in Pi.

Launch Pi from this directory:
```bash
pi
```
Then type inside the interactive Pi prompt (not the shell):
```text
/skill:bentar Create a 45-second episode about why AI can be wrong but confident. Use TIR and NOL, casual Indonesian, Gemini TTS and HyperFrames.
```
If project trust is requested, review the repository before trusting it. If a running Pi session does not list the skill, use `/reload` or restart Pi. Check for naming conflicts, disabled discovery, or an outdated Pi release. For diagnosis, launch `pi --skill .agents/skills/bentar` from the root. Official docs: https://github.com/earendil-works/pi/blob/main/packages/coding-agent/docs/skills.md .

## Validate / audition (run at workspace root)
```bash
uv run python .agents/skills/bentar/scripts/check_assets.py
uv run python -m unittest discover -s .agents/skills/bentar/tests -v
uv run python .agents/skills/bentar/scripts/generate_speech.py --audition --output episodes/voice-audition --max-requests 4
```
Use `python` or `python3` instead of `uv run python` if preferred. Listen to all four voices before approving.

## Offline smoke test — test tones, never publish
```bash
uv run python .agents/skills/bentar/scripts/generate_speech.py --dialogue .agents/skills/bentar/examples/dialogue.json --output episodes/demo-test/audio --mock
uv run python .agents/skills/bentar/scripts/check_voice.py episodes/demo-test/audio --allow-mock
```
Use new output folders for repeated runs; no overwrite. Real speech generation uses the same command without `--mock`; use `--dry-run` first for zero API calls. See `.agents/skills/bentar/VOICE.md` for all rules.

## Runtime separation

- `.agents/skills/bentar/`: portable, versioned skill and assets. Copy the whole folder into another project's `.agents/skills/` to reuse.
- `.env`: private workspace configuration.
- `.cache/bentar/gemini/`: cached raw WAVs; no automatic provider fallback.
- `episodes/`: generated audio, composition sources, QA notes, rendered MP4s.
- `voice-references/`: owner-approved reference WAVs and approval record, not voice cloning input.

Runtime outputs, secrets and caches are ignored by Git by default; export or explicitly version episode sources if wanted. No actual Gemini narration, runtime Pi executable, HyperFrames renderer, or MP4 is bundled. Voice IDs and provider contract are preserved from v2; live API and final rendering require local verification. See skill `VALIDATION.md`.
