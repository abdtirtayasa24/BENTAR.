# BENTAR. canonical voice approval

- Status: `approved` for all four character identities, based on the owner's listening approval
- Approval date: 2026-12-08
- Owner: Abdul F. Tirtayasa
- Provider: Gemini Developer API (`gemini`)
- Exact model: `gemini-3.8-flash-tts`
- Voice registry version: `1.0.0`
- Language: `id-ID`
- Source: `episodes/voice-audition/`

| Character | Voice ID | Identity version | Reference audio (workspace-relative) | SHA-256 |
|---|---|---|---|---|
| TIR | `Fenrir` | `TIR/v1` | `voice-references/tir-reference.wav` | `0d90ad09b3b888cb924c5830d7c28ed68694c757c245f63dc570df3e8aa45d9c` |
| NOL | `Charon` | `NOL/v1` | `voice-references/nol-reference.wav` | `de90027c4f482b0e86cc90ae053c6e341931acaa3eb9258a49854566a7a0e826` |
| KOMA | `Sulafat` | `KOMA/v1` | `voice-references/koma-reference.wav` | `8d2dd44cd484ad2d796d4026cab881155dd5ad2f047b3951e763ddde79bbb030` |
| RUSUH | `Puck` | `RUSUH/v1` | `voice-references/rusuh-reference.wav` | `fa5246c1b7345f5445572454c16185ba51d25cdb248293bb8a77e42b3ea37f7d` |

## Global voice style

Native everyday Indonesian from Greater Jakarta. Natural gua-lu register when the text uses it; preserve every word and natural English code-switching. Close-mic clean dry studio dialogue, no music, no sound effects, no radio-announcer delivery, no invented words. Speak the transcript only.

## Character styles and emotion configurations

The approved identity configuration includes all emotion instructions below. The audition WAVs are the `neutral` take for each character; they are not separate listening tests of the other emotions.

### TIR

Young adult Indonesian male, thoughtful, skeptical, conversational, medium pace, restrained dry humour; avoid hype.

- `neutral`: Relaxed and curious.
- `skeptical`: Subtly skeptical with a short thoughtful pause.
- `excited`: Engaged and animated, not shouting.
- `reflective`: Slow slightly, thoughtful.

### NOL

Precise, matter-of-fact, dry, even rhythm, clear consonants, understated robot-like logic but natural human intelligibility. No electronic filter.

- `neutral`: Calm and factual.
- `skeptical`: Deadpan correction.
- `excited`: Slightly quicker but restrained.
- `reflective`: Measured, neutral.

### KOMA

Warm, gentle, reflective and empathetic; natural soft voice, slower cadence, thoughtful pauses without melodrama.

- `neutral`: Gentle curiosity.
- `skeptical`: Soft, questioning, never accusatory.
- `excited`: Bright and curious.
- `reflective`: Intimate and contemplative.

### RUSUH

Playful, energetic, mischievous, spontaneous, punchy comedic timing, casual Jakarta slang, lively pitch changes without shrieking or clipping.

- `neutral`: Playfully casual.
- `skeptical`: Cheeky sarcasm.
- `excited`: Quick comic surprise, controlled loudness.
- `reflective`: Brief unexpected sincerity.

## Provenance and verification

- `voices.snapshot.json` and `timeline.json` are byte-for-byte audition records. The snapshot retains its pre-approval status, and the timeline paths point to the original audition files.
- `check_voice.py episodes/voice-audition` passed without `--allow-mock`: 4 turns, 9 caption cues, 26.640 seconds, exact WAV samples, and valid captions and mouth envelopes.
- The timeline records `mock: false`, four Gemini requests, and zero cache hits. The dialogue, voice IDs, identity versions, and request keys match the snapshot. The WAV samples match the cached Gemini responses after the recorded gain staging and differ in length from the built-in mock tones.
- These WAVs are listening references only. They were copied, not regenerated or uploaded. No Gemini API calls were made for this approval.
