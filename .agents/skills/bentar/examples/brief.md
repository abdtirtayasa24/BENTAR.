# Brief template and example
Minimum brief: topic. Optional: series, audience, duration, language, platform, tone, cast, must-include claims, CTA, sources, narration voice, output type. Record defaults when absent. Example topic: “Kenapa AI bisa terdengar yakin meskipun salah?”

Sample decision: DECODE; Indonesian, 45s target, 9:16, TIR + NOL, conversational, no CTA, actual duration to be set after VO. This is an illustrative storyboard, not a verified publication script; source-check model claims first (e.g. official technical explanations and papers on model calibration and hallucination), cite sources in episode notes and end credits or description as appropriate.

| Scene | Start | Dur | Sample narration / dialogue | Visual / acting | Transition |
|---|---:|---:|---|---|---|
| hook | 0 | 3 | “AI bisa salah dengan pede banget.” | Ink headline, TIR skeptical | hard cut |
| setup | 3 | 7 | “Cara AI menyusun jawaban bukan jaminan jawabannya benar.” | TIR left, NOL right; caption | slide |
| mechanism | 10 | 12 | “Model bahasa memprediksi kelanjutan teks. Pola yang masuk akal belum tentu fakta.” | Diagram context → predicted text; NOL exact clicks | marker reveal |
| example | 22 | 10 | “Bayangin jawaban yang lancar, tapi sumbernya ternyata nggak ada.” | Fictional source card clearly labeled example; coral contradiction | cut |
| reframe | 32 | 10 | “Jadi jangan ukur kebenaran dari seberapa meyakinkan jawabannya. Cek bukti dan sumbernya.” | Signature Bentar beat, NOL deadpan | hold |
| end | 42 | 3 | “Datanya mana?” | NOL reaction, BENTAR. wordmark | cut |

For production, add per scene: composition ID, actual start/duration, text blocks, caption chunk times, selected character assets and expressions, positions, motions, transition duration, audio track, source IDs. Recalculate all timings from actual voice; avoid overlap and keep total duration explicit. Store a source ledger of URL/title/date/claim, including qualifiers. Final agent prompt example: “Create this episode using BENTAR. SKILL.md and HyperFrames. Verify claims, generate/record VO only if available and authorized, render and report validation.”
