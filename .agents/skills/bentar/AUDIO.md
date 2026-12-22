# BENTAR. Audio Production Bible — v1.0

## Authority and activation
Read for every full episode after VOICE.md and before locking motion timing. This file governs non-speech audio and final mixing; VOICE.md remains authoritative for speech, approved registries, budgets, immutable takes and sample-derived timing. BRAND.md, DESIGN.md and series rules remain unchanged. Installed HyperFrames documentation governs renderer syntax. A normal `/skill:bentar <brief>` includes sound design by default; respect explicit silent, voice-only, brief-only or no-music requests. Do not install tools, incur paid usage or alter canonical assets without authorization.

## Creative principles
Dialogue is the foreground; music supplies emotional continuity; effects communicate events, contrast or jokes. Silence is a valid creative cue. Never attach a sound to every motion. Use instrumental beds without distracting vocals, avoid generic corporate music, meme audio copied from creators, excessive whooshes, and aggressive volume jumps. Make sound choices autonomously and record assumptions.

## Sonic identity (creative defaults, not approved recordings)
| Series | Music direction | Effects and timing |
|---|---|---|
| NGOMONGIN | Sparse playful electronic/funk, roughly 95–125 BPM | Dry pops, error blips, short impacts, record-stop style original effects; silence before key punchlines |
| 03:00 AM | Sparse ambient, soft analog textures, roughly 55–80 BPM or unmetered | Subtle air, soft pulses, restrained transitions, reflective gaps |
| SIDE QUEST | Curious minimal electronic, roughly 80–110 BPM | Discovery pings, soft mechanical clicks, restrained reveals |
| Other | Infer a single mood from the brief | Use only story-bearing cues |

TIR: dry, subtle clicks; NOL: precise restrained digital pings; KOMA: soft airy accents; RUSUH: playful impacts and glitches. These are optional acting accents, not changes to voices or compulsory entrance sounds. Avoid caricature on sensitive topics. Prefer one coherent bed and a small reusable sound palette. Create a recurring original sonic logo only after owner approval; never alter visual credit.

## Acquisition and cost policy
1. Reuse local assets with documented publication rights, if available. The current repository has no dedicated BGM/SFX library; do not assume one exists.
2. Inspect installed HyperFrames audio/media skills and available providers. Use only verified, available routes under [the capability notes below](#hyperframes-capabilities-and-guardrails). Do not assume a particular slash command, model, API or authentication exists.
3. For short non-speech cues, prefer original deterministic procedural synthesis (Python standard library WAV generation or available FFmpeg filters); use envelopes to avoid clicks, fixed seeds for noise, and audition the results. Synthetic test tones from voice_audio.py are never production speech or a substitute for designed effects.
4. For music, prefer cleared instrumental assets or original procedural music if suitable. External generated music/SFX requires verified usage rights, available credentials and an authorized budget. Free access does not imply commercial rights. No new dependency installation without approval. If no suitable bed is available, use voice plus effects or intentional silence and disclose the fallback. Do not fabricate assets or licensing.
5. For retrieved assets record source URL, creator, license/version, attribution obligations, modifications and acquisition date; for generated assets record generator/model, prompt or script, seed if supported, terms and output hash. Verify commercial publication, modification, reuse and source-package redistribution rights separately. Reject unknown, incompatible or unverified rights; if an asset permits use in the export but not standalone redistribution, do not bundle it in shared sources. Document how to reacquire it and disclose any resulting source limitation. Keep secrets out of manifests. Supply required publication attributions without changing the permanent credit.

## HyperFrames capabilities and guardrails
- **Reuse and retrieval:** installed `media-use` documents `resolve --type bgm|sfx` (choose one type), `--candidates`, `--reuse`, local ingest and `--local-only`. Start with existing cleared files/cache and offline options. HeyGen catalog search for BGM/SFX depends on eligible auth and terms; Openverse offers CC0/CC BY SFX (check the original listing and credit CC BY). The installed `media-use/audio/assets/sfx/` bundle is an offline SFX option; check its `CREDITS.md` and the original asset terms, not just the search metadata. Catalog access and bundling do not prove redistribution rights.
- **Generation:** `media-use generate --type music` uses HyperFrames credits. The audio helper also documents cloud Lyria (key and billing/terms check) and local MusicGen (model/dependencies and license check). Neither is a default: the helper can fall back automatically and attempt installs. Do not run auto mode or any path with an unauthorized install, download of tooling or paid call, even if credentials are present. Use retrieval-only or offline controls where supported, with the provider and cost verified before network use. HyperFrames TTS and its fallback chain are not part of BENTAR. speech production. The documented SFX resolver retrieves or reuses assets; use local procedural tools for original SFX instead of assuming an SFX generator exists.
- **Composition and inspection:** installed `hyperframes` and `media-use` document timed local `<audio>` clips with unique IDs, source trims, gain, fades, volume envelopes for dialogue-timed ducking, and optional effects/buses. Check `format.md` and `mixing.md` in the respective skills for current syntax; use their launcher and verify support in the selected release. The CLI documents `audio` analysis and `normalize-audio`; gain adjustment is not a substitute for measuring the encoded master. Use existing FFmpeg for deterministic premixing and metering if needed.

## Voice-first execution
1. Research and script using existing series rules. Plan mood and tentative audio cues during storyboard.
2. Generate and validate approved speech using the existing generate_speech.py and check_voice.py workflow. Preserve audio/voiceover.wav, timeline.json, captions.json, mouth.json and turn WAVs unchanged. If voice is unavailable, follow the existing VOICE.md/SKILL.md blocker rules.
3. Read actual audio/timeline.json and align cues to measured turns and visual events. Use seconds relative to the root; no estimated speaker switches. Choose final root duration according to VOICE.md, frame rate and series constraints (NGOMONGIN 60–90 seconds inclusive). Do not stretch, trim or speed speech to fit music. Revise the script/take through the approved workflow if needed.
4. Create `sound-design/plan.json` using the [V4 mix defaults](#mixing-and-mastering) for new narrated episodes, even when reusing an older episode's scripts. Acquire/generate assets into `sound-design/assets/`. Keep audio/ exclusively for existing voice package. Use unique asset names and relative paths. Do not modify canonical assets. Keep source stems, provenance and reproducible commands.
5. Compose BGM and SFX against final timing; use installed HyperFrames audio features where verified. Alternatively pre-mix non-speech stems or a full master with FFmpeg if available. Select exactly one rendering route: (A) original combined voice WAV once plus BGM/SFX tracks, or (B) one pre-mixed master containing voice and all non-speech tracks, with original VO and individual stems not mounted. Keep sample zero of the combined voice WAV aligned to root time zero in either route. Never play both master and original speech, or individual dialogue turns alongside combined voiceover. Do not drive captions or mouth animation from the music/master waveform.
6. Validate timing, listen, measure the encoded final mix, correct defects and rerender/remux as necessary. Retain original voice QA and mandatory brand/encoded-frame QA. If timing changes, update audio cues, visual timing, root duration and credit lifetime together.

## Episode output
```
episodes/<slug>/
  dialogue.json
  audio/                         # existing immutable voice package
  sound-design/
    plan.json                    # cue sheet and creative intent
    assets/                      # local BGM/SFX files
    provenance.json              # source, rights, hash, generation details
    mix/                         # optional stems/master, logs and commands
    qa.md                        # measured and listening results
  ...                            # existing HyperFrames sources and MP4
```
Resolve asset paths relative to the episode or the composition as required by the installed renderer. Copy assets into the composition project if it is nested; do not rely on remote audio URLs during rendering. New takes/mixes use new versioned output paths, never overwrite voice packages. If a reusable canonical library is later approved, place it under assets/audio/ in the skill with a license manifest; until then do not create or modify canonical library assets.

## Cue sheet example (illustrative; replace with actual durations/assets)
```json
{
  "version": 1,
  "series": "NGOMONGIN",
  "duration_s": 75,
  "voice_source": "audio/voiceover.wav",
  "voice_gain_db": 0,
  "render_route": "single master",
  "cues": [
    {"id":"bed01","role":"bgm","asset":"sound-design/assets/bed.wav","start_s":0,"duration_s":75,"source_offset_s":0,"gain_db":18,"fade_in_s":0.3,"fade_out_s":0.8,"purpose":"comic continuity"},
    {"id":"fx01","role":"sfx","asset":"sound-design/assets/error.wav","start_s":12.4,"duration_s":0.25,"source_offset_s":0,"gain_db":12,"fade_in_s":0.005,"fade_out_s":0.04,"purpose":"verified visual error reveal"}
  ],
  "ducking": {"enabled":false,"additional_gain_db":-6,"attack_s":0.15,"release_s":0.35},
  "silence_windows": [],
  "assumptions": []
}
```
The example uses the V4 defaults below. Apply each gain once, either on individual cues or on their shared track, never both. Actual cues must be finite, nonnegative in start/offset, positive in duration, within root duration and available source length unless a seamless loop is explicitly prepared. Fades must fit cue duration. Use unique IDs and renderer-compatible track allocation. Log any intentional overlap, looping or silence (whether music-only or all non-speech). Resolve ducking from actual dialogue intervals or a verified mixer sidechain. Use deterministic envelopes, not browser timers or unverified GSAP volume automation. Confirm fades, offsets and gains survive encoded output. If renderer features are absent, pre-mix with available FFmpeg rather than invent syntax.

## Mixing and mastering
Use the **approved `bukti-godel` V4 mix** for every new narrated episode unless the brief overrides it. Set **dialogue 0 dB, music +18 dB, effects +12 dB, ducking off** relative to the prepared stems. These are absolute fader settings, not boosts to add to a previous mix. Default to one premixed master (route B). Apply gains once in floating point before mastering, never to the voice registry or immutable takes. Record actual gains in `sound-design/plan.json` and explain deviations in `sound-design/qa.md`.

- Match the V4 balance, not just the fader positions. With speech and music both active, aim for music roughly **4 LU below dialogue** (V4: 3.77–4.50 LU). Compare both stems over the same representative passages after gain and before mastering. For differently leveled assets, trim the source stems to match the balance without clipping or masking dialogue. Leave ducking off unless speech is masked.
- Use sparse effects, generally below dialogue unless a brief non-dialogue punchline warrants emphasis. Avoid masking consonants. Use short smooth envelopes and appropriate fades; no accidental clipping or abrupt loop seams.
- If ducking is needed, use actual voice timings; typical attack 100–200 ms and release 250–500 ms, adapt to gaps. Avoid pumping. Do not fill every pause; let comedic or reflective silence work.
- Retain mono voice original; use stereo music/effects when useful, check mono compatibility and phone speaker playback. Prefer a 48 kHz PCM WAV mix intermediate where available; do not resample canonical 24 kHz voice files in place.
- Target **-15 LUFS integrated** on the final encoded file (within ±1 LU), with true peak <= -1 dBTP. Start mastering with `loudnorm=I=-15:TP=-1.6:LRA=9` for encoding headroom. Measure after channel conversion and AAC encoding; if outside tolerance, adjust the master and recheck. The approved V4 stereo 48 kHz AAC measured −15.03 LUFS and −1.54 dBTP; those are reference readings, not exact targets. Use FFmpeg loudnorm measurement (and measured two-pass mastering if necessary). Verify after encoding; sample peaks/RMS are not LUFS or true peak.

Example measurement (not a render command):
```bash
ffmpeg -hide_banner -i episodes/<slug>/final.mp4 -vn -af loudnorm=I=-15:TP=-1.6:LRA=9:print_format=json -f null -
```
Read input_i and input_tp for the actual encoded file. Adjust actual path and verify FFmpeg availability. If measurement is unavailable, record it as not run, never invent a result. Do not mark a master verified without the required measurement/listening checks.

## Quality gate and delivery
- For narrated episodes, existing `check_voice.py` passes for the unchanged production voice package; no mock/alternate speech presented as approved.
- All cues resolve to real local files with documented rights and hashes; durations and offsets valid; no duplicates or unintended silence.
- Dialogue, captions, mouths, motion events and SFX synchronized; music ducks without masking speech; no clicks, clipping or distracting transitions.
- For audible exports, listen to the complete encoded output on headphones and check phone/mono playback where available. Measure final loudness and true peak; fix material failures. Inspect actual audio stream/duration with ffprobe if available. For requested silent exports, verify the encoded output is silent and record mix measurements as not applicable.
- Existing HyperFrames validation, brand validator and encoded credit inspection remain mandatory. Check the actual series duration. Disclose any fallback and do not label it full sound design. Lack of a cleared music bed does not authorize replacing speech or shipping a silent narrated episode; follow the voice blocker rules.
- Deliver the cue sheet, provenance, applicable publication credits, permitted local assets, any mix sources/commands needed to reproduce the selected route, and QA notes. Report music/effect sources, mix route, measured LUFS/dBTP, checks, missing tools/assets, licensing or cost limitations, and the actual final MP4 path only if rendered and cleared. If required listening or measurement cannot be performed, mark audio QA incomplete and provide source or an explicitly labeled preview only, subject to existing stricter delivery gates.
