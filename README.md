# BENTAR. — Pi Coding skill runtime v3.0

This workspace installs the BENTAR. creative and speech-generation skill at `.agents/skills/bentar/`. No Pi extension or custom slash-command registration is needed for supported Pi versions. The skill contains the visual assets and runtime. The workspace `voice-references/` folder holds approved recordings, the OpenRouter HeyGen registry, and the OpenRouter Gemini approval records.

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

## NGANTOR — office skits

In Pi, give [NGANTOR](.agents/skills/bentar/references/series/NGANTOR.md) a workplace situation or leave it to choose one:

```text
/skill:bentar NGANTOR Printer macet
/skill:bentar NGANTOR
/skill:bentar NGANTOR Rapat lima menit — storyboard only
```

By default this requests a complete, roughly 45-second Indonesian cartoon skit. The cast act out the joke through gestures, prop interactions and silent reactions using the existing v1 rigs. No 2.5D flag is needed.

## Visual defaults

New episodes use the [top-center credit badge](.agents/skills/bentar/BRAND.md#mandatory-video-attribution) and the [full-canvas layout rules](.agents/skills/bentar/DESIGN.md#frame-and-layout). See the [1080×1920 placement sample](.agents/skills/bentar/examples/credit-top-center.png). Existing exports are unchanged; if you choose to re-export an older source under the current contract, refresh its copied `assets/tokens.css` and `components/credit.css` before running `check_brand.py`.

## Opt-in cinematic 2.5D

The optional [cinematic profile](.agents/skills/bentar/references/ANIMATION_2_5D.md) adds layered stages, shot plans and owner-approved front-view rigs. Explicitly request 2.5D to use it; the legacy profile remains the production default. The same reference provides offline build and QA commands for the silent TIR/RUSUH proof.

## Episode audio

Full episodes include sound design by default. [VOICE.md](.agents/skills/bentar/VOICE.md) governs approved speech and timing; [AUDIO.md](.agents/skills/bentar/AUDIO.md) governs music, effects, mixing and the audio delivery gate.

New narrated episodes default to the [approved `bukti-godel` V4 mix](.agents/skills/bentar/AUDIO.md#mixing-and-mastering): dialogue 0 dB, music +18 dB, effects +12 dB, ducking off. Apply these gains once to prepared stems. Match music to roughly 4 LU below dialogue during speech, then verify the encoded master at −15 LUFS integrated (±1 LU) and no higher than −1 dBTP.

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

## Voice provider selection

Direct Gemini remains the default. To use OpenRouter, set `OPENROUTER_API_KEY` and choose an `OPENROUTER_TTS_MODEL` in `.env`:

| `OPENROUTER_TTS_MODEL` | Cast and requirements |
|---|---|
| `heygen/heygen-voice-1-turbo:free` (default if unset) | Approved TIR/Bram, NOL/Weston, KOMA/Nadine, RUSUH/Gareth. Requires FFmpeg. |
| `google/gemini-3.8-flash-tts` | Paid; all four voices are [approved on this route](voice-references/approval.md#openrouter-gemini--workspace-wide-approval) (TIR/Fenrir, NOL/Charon, KOMA/Sulafat, RUSUH/Puck). Uses the Gemini delivery styles. No FFmpeg needed for speech generation. |

Use `--openrouter` to start with the configured model, or `--openrouter-fallback` to try the direct Gemini API first. Start with a dry run:

```bash
python .agents/skills/bentar/scripts/generate_speech.py --dialogue episodes/<slug>/dialogue.json --output episodes/<slug>/audio --openrouter-fallback --dry-run
```

Remove `--dry-run` to run. On HTTP 429 or exhausted transient Gemini retries, fallback starts the **entire** take from turn one if the shared request budget can cover it. It never mixes providers or substitutes another OpenRouter model. Gemini via OpenRouter stays `alternate` without a matching workspace or episode listening approval that covers every speaker; see [VOICE.md](.agents/skills/bentar/VOICE.md#openrouter-generation-fallback-and-previews). Use `check_voice.py <folder> --allow-alternate` for preview QA, not for production approval. Custom voice maps (`--openrouter-preview VOICE_MAP` and `--openrouter-fallback VOICE_MAP`) remain HeyGen-only previews. See the [voice workflow](.agents/skills/bentar/VOICE.md#openrouter-generation-fallback-and-previews).

## Runtime separation

- `.agents/skills/bentar/`: portable, versioned skill and assets. Copy the whole folder into another project's `.agents/skills/` to reuse.
- `.env`: private workspace configuration.
- `.cache/bentar/gemini/` and `.cache/bentar/openrouter/`: independent caches. No fallback without explicit CLI opt-in.
- `episodes/`: generated audio, composition sources, QA notes, rendered MP4s.
- [`voice-references/`](voice-references/): owner-approved reference WAVs and archived audition metadata for direct Gemini, OpenRouter HeyGen, and OpenRouter Gemini. These recordings are never sent to a speech provider. Copy this directory with the skill when moving the approved OpenRouter setup to a new workspace.

Runtime outputs, secrets and caches are ignored by Git by default; export or explicitly version episode sources if wanted. The Pi executable, the HyperFrames renderer, and episode MP4s are not bundled. See [`voice-references/approval.md`](voice-references/approval.md) and the skill's `VALIDATION.md`.
