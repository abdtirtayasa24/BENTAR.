# BENTAR. voice approvals

These WAVs are local listening references, not synthesis inputs. Use the folder matching the provider and model in the episode's `timeline.json`. Direct Gemini is the default. OpenRouter HeyGen and OpenRouter Gemini are approved for explicit selection or fallback.

## Gemini approval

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
| TIR | `Fenrir` | `TIR/v1` | `voice-references/gemini/tir-reference.wav` | `0d90ad09b3b888cb924c5830d7c28ed68694c757c245f63dc570df3e8aa45d9c` |
| NOL | `Charon` | `NOL/v1` | `voice-references/gemini/nol-reference.wav` | `de90027c4f482b0e86cc90ae053c6e341931acaa3eb9258a49854566a7a0e826` |
| KOMA | `Sulafat` | `KOMA/v1` | `voice-references/gemini/koma-reference.wav` | `8d2dd44cd484ad2d796d4026cab881155dd5ad2f047b3951e763ddde79bbb030` |
| RUSUH | `Puck` | `RUSUH/v1` | `voice-references/gemini/rusuh-reference.wav` | `fa5246c1b7345f5445572454c16185ba51d25cdb248293bb8a77e42b3ea37f7d` |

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

- `gemini/voices.snapshot.json` and `gemini/timeline.json` are byte-for-byte audition records. The snapshot retains its pre-approval status, and the timeline paths point to the original audition files.
- `check_voice.py episodes/voice-audition` passed without `--allow-mock`: 4 turns, 9 caption cues, 26.640 seconds, exact WAV samples, and valid captions and mouth envelopes.
- The timeline records `mock: false`, four Gemini requests, and zero cache hits. The dialogue, voice IDs, identity versions, and request keys match the snapshot. The WAV samples match the cached Gemini responses after the recorded gain staging and differ in length from the built-in mock tones.
- These WAVs are listening references only. They were copied, not regenerated or uploaded. No Gemini API calls were made for this approval.

## OpenRouter approval

- Status: `approved` for all four character identities after the owner's listening approval
- Approval date: 2026-12-08
- Owner: Abdul F. Tirtayasa
- Provider: OpenRouter (`openrouter`), HeyGen `heygen/heygen-voice-1-turbo:free`
- Language: `provider.options.heygen.language: id`
- Active registry: [`openrouter/voices.approved.json`](openrouter/voices.approved.json), version `1.0.0`
- Source: `episodes/openrouter-voice-audition/preview/` (four live requests, 27.003 seconds)

| Character | Voice ID | Identity | Neutral delivery tag | Reference WAV | SHA-256 |
|---|---|---|---|---|---|
| TIR | `bram` | `TIR/openrouter-v1` | `slightly curious` | [TIR](openrouter/tir-reference.wav) | `87dd593c636160a69930c8f228cfb57c9a08a4c51d5bdfea185c94913d37f5a3` |
| NOL | `weston` | `NOL/openrouter-v1` | `matter-of-fact` | [NOL](openrouter/nol-reference.wav) | `b4e46a7d9e61a0c9c95b060158c790493103a5f7d52c8a414bb31720aa3478d0` |
| KOMA | `nadine` | `KOMA/openrouter-v1` | `gentle` | [KOMA](openrouter/koma-reference.wav) | `3af4696a7c08d3909f70c44b3df63475b00484dc61edea3b1b259ccf61767afb` |
| RUSUH | `gareth` | `RUSUH/openrouter-v1` | `playful` | [RUSUH](openrouter/rusuh-reference.wav) | `67fdee246143bacfaf45588cd1c5b12997ef86b939016b5b8925925cb527cc24` |

`openrouter/dialogue.json`, `openrouter/timeline.json`, and `openrouter/voices.snapshot.json` are unchanged audition records. The timeline's `turns/` paths point to the original audition, and the archived snapshot still lists preview identities. The approved registry assigns versioned identities without changing the audition payload. Only the neutral performance for each voice was heard as part of this audition; other delivery tags are not separate listening approvals. The approved WAVs were copied byte-for-byte, not synthesized again or uploaded.

## OpenRouter Gemini — episode-specific approval

- Owner: Abdul F. Tirtayasa · 2026-12-10.
- Approved: `RUSUH/v1` / `Puck`, on OpenRouter `google/gemini-3.8-flash-tts`, **for BACOTIN JAVASCRIPT only**. No other episode, actor, provider or voice-settings change is approved here.
- [Approval record](openrouter-gemini/bacotin-javascript/approval.json) · [Reviewed excited opening-line take](openrouter-gemini/bacotin-javascript/rusuh-reference.wav). The reference is a byte-for-byte copy of the preview turn, not a synthesis input. The original preview remains labeled `alternate`.

## OpenRouter Gemini — workspace-wide approval

- Owner: Abdul F. Tirtayasa · 2026-12-18. Approved for future BENTAR. episodes when this route is selected.
- Provider: `openrouter`; model: `google/gemini-3.8-flash-tts`; language: `id-ID`. The approved Gemini voice IDs and delivery settings are unchanged. The default provider and the free HeyGen approval are unchanged.
- [Approval record](openrouter-gemini/approval.json) binds the canonical settings hash and all four exact WAV hashes. The source audition used four paid requests and is 27.880 seconds combined; its original [timeline](openrouter-gemini/timeline.json) and [registry snapshot](openrouter-gemini/voices.snapshot.json) remain labeled `alternate`. The four WAVs were copied byte-for-byte from its neutral takes. No new API calls were used for approval.

| Character | Voice | Identity | Approved reference |
|---|---|---|---|
| TIR | `Fenrir` | `TIR/v1` | [TIR](openrouter-gemini/tir-reference.wav) |
| NOL | `Charon` | `NOL/v1` | [NOL](openrouter-gemini/nol-reference.wav) |
| KOMA | `Sulafat` | `KOMA/v1` | [KOMA](openrouter-gemini/koma-reference.wav) |
| RUSUH | `Puck` | `RUSUH/v1` | [RUSUH](openrouter-gemini/rusuh-reference.wav) |

The prior *BACOTIN JAVASCRIPT* record is retained so that episode's original take remains independently verifiable.
