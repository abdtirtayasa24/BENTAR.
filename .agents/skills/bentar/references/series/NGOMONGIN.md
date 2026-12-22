# BENTAR. — NGOMONGIN

> Series production guideline · v1.1
> **Tagline:** Bahasa programming boleh beda-beda. Penderitaan programmer tetap sama.

## 1. Purpose and activation

NGOMONGIN is a recurring BENTAR. motion-video comedy series that roasts one programming language per episode. Its humor comes from real technical quirks, controversial design choices, tooling frustrations, and recognizable developer culture—not fabricated facts.

Apply this guideline whenever the user requests an episode of NGOMONGIN, including a title matching `NGOMONGIN <PROGRAMMING LANGUAGE>`.

### Minimal trigger

```text
/skill:bentar NGOMONGIN PHP
```

Optional episode metadata and target duration:

```text
/skill:bentar NGOMONGIN RUST — Episode NGOMONGIN_006, 75 seconds
```

The language is the only required episode-specific input. Infer the remaining creative decisions from this guideline and the existing project. Do not ask the user to supply roast material, research sources, dialogue, or a storyboard.

If no episode number is supplied, use the next available number from the project's episode registry if one exists. Otherwise, omit the number or use the project's established unnumbered convention; do not invent a sequence or overwrite an existing episode. Follow the repository's naming and output conventions.

## 2. Series identity

| Attribute | Default |
| --- | --- |
| Series | NGOMONGIN |
| Title | `NGOMONGIN <LANGUAGE>` (uppercase) |
| Characters | TIR + RUSUH |
| Genre | Tech satire, developer comedy, conversational roast |
| Spoken language | Informal Bahasa Indonesia, natural Indonesian tech vocabulary |
| Duration | 60–90 seconds (mandatory; target 75 seconds by default) |
| Focus | One language per episode; references to other languages only as supporting jokes |
| Audience | Developers, programmers, CS students, and technically curious viewers |
| Tone | Sharp, playful, chaotic, sarcastic, technically literate |

This file supplements the existing BENTAR. skill. Inherit all canonical branding, character definitions, assets, credits, visual identity, technical stack, rendering, audio, and delivery requirements from the repository. Do not redefine them here. If this guideline conflicts with canonical character or production rules, follow those rules while preserving NGOMONGIN's editorial purpose.

NGOMONGIN is not a tutorial, a language ranking, a benchmark video, or a serious argument that a language is worthless. It is a comedy show about the absurd compromises programmers live with.

## 3. Character dynamics

Use the canonical TIR and RUSUH personas. The following are their functional roles within this series, not replacements for their existing character definitions.

- **TIR:** Establishes context, demonstrates the real technical behavior, challenges exaggerations, and occasionally delivers a dry counter-roast. Do not reduce TIR to a textbook narrator.
- **RUSUH:** Makes outrageous accusations, dramatizes developer frustration, escalates the absurdity, and delivers sharp punchlines. Do not make every joke a technically false assertion.
- **Together:** Maintain genuine back-and-forth. Either character may be wrong, correct, surprised, or the target of a joke. A developer's misuse of a language can be funnier than a language defect.

Use conversational Indonesian (e.g., gua/lo, if consistent with the canonical voices). Mix in familiar technical English naturally. Avoid forced slang, repetitive insults, excessive profanity, or explanatory dialogue that sounds like documentation being read aloud.

## 4. Autonomous research — mandatory before scripting

The production agent owns research. The user is not expected to fill placeholders or supply examples.

### 4.1 Discover candidate material

Research the target language and its ecosystem. Look for:

- Documented technical quirks, counterintuitive semantics, and inconsistent APIs.
- Controversial design choices, historical baggage, and backwards-compatibility compromises.
- Recurring developer complaints about syntax, errors, compilation, debugging, deployment, performance, dependency management, or tooling.
- Community memes, stereotypes, recurring arguments, and recognizable developer rituals.
- Reproducible code behavior with surprising output or errors.
- Contradictions between a language's reputation or marketing and the everyday experience of using it.
- Legitimate strengths or modern improvements that can undermine an unfair stereotype and create a comedic reversal.

Do not force every category into one episode. Research broadly, then select a narrow, coherent comedic angle.

### 4.2 Source hierarchy

| Source | Appropriate use |
| --- | --- |
| Official language documentation, specifications, standard-library references | Semantics, syntax, API behavior, guarantees |
| Official release notes, proposals, maintainers' explanations | Historical changes, design rationale, version-dependent behavior |
| Official compiler/runtime/tooling documentation | Implementation-specific behavior and toolchain limitations |
| Reproducible local tests or public runnable examples | Confirming the precise behavior shown on screen |
| GitHub issues/discussions, Stack Overflow, Reddit, Hacker News | Developer frustrations, memes, disagreements, community sentiment |
| Credible technical articles, surveys, or benchmark reports | Ecosystem context and carefully scoped empirical claims |

Use the tools available in the production environment to research. Open and inspect relevant sources rather than relying on search snippets alone. Prefer primary sources for factual claims. Community posts are evidence that a sentiment or joke exists, not proof that the underlying technical accusation is true or that most developers agree.

Search for recurring patterns across independent discussions before presenting a complaint as widespread. Do not manufacture a controversy, quotation, consensus, statistic, or source URL. Do not reproduce other creators' jokes verbatim; write original dialogue inspired by documented behavior and community culture.

### 4.3 Select the roast angle

Shortlist candidate premises and assess each on four dimensions:

1. **Factual strength:** Can the technical premise be verified?
2. **Relatability:** Will the intended audience recognize the pain or understand it quickly?
3. **Comedic potential:** Does the premise support escalation, contrast, or a surprising reversal?
4. **Visual potential:** Can motion graphics or a short code demo communicate it without a lecture?

Use one main premise and up to two supporting premises. Prefer two or three strong, connected jokes over a rapid list of unrelated language flaws. Choose a single memorable closing punchline.

### 4.4 Verify before writing

For every material technical claim:

- Check the relevant language version and runtime, compiler, framework, or implementation.
- Separate language-level semantics from ecosystem, framework, developer, or tooling problems.
- Distinguish historical issues from current behavior. A fixed problem may be roasted only with clear historical framing.
- Check whether the claim is universal, implementation-specific, configuration-dependent, or simply a stereotype.
- If showing executable code, run the example where practical and record the actual output. Use a safe, isolated example; never run destructive or untrusted code.
- If the example cannot be executed, verify it against authoritative documentation and do not claim it was tested. Avoid demonstrations whose result remains uncertain.
- Never invent a benchmark, adoption percentage, performance multiplier, or popularity ranking. Such claims require a credible, dated source and meaningful measurement context.

If external research is unavailable, use accessible authoritative local material and reproducible checks where possible. Clearly record the verification limitation. Do not invent research or sources. Omit unverifiable claims; if the central premise cannot be supported, mark the brief as blocked or research-limited and do not present the episode as fact-checked.

## 5. Research notes and evidence

Before scripting, create a compact research note using the existing project convention. If none exists, use `research.md` within the episode workspace.

Suggested structure:

```markdown
# NGOMONGIN <LANGUAGE> — Research

Research date: YYYY-MM-DD
Language/runtime version: <version or scope>
Main roast angle: <one sentence>

| Premise | Classification | Evidence / URL | Version or caveat | Status |
| --- | --- | --- | --- | --- |
| <claim> | Technical fact / historical fact / community sentiment / satire | <source> | <scope> | Verified / excluded / unverified |

## Code demonstrations
- Code, environment, actual output, and test status.

## Fair counterpoint
- Legitimate strength or relevant correction.

## Selected material
- Main roast premise and supporting premises.
- Rejected material and why, if relevant.
```

Record at least one authoritative technical source and one independently sourced community theme where available. Every technical premise used in the final episode must have corresponding evidence. Original punchlines do not require citations, but their factual premises do.

Keep detailed citations in production notes and follow the repository's conventions for any public source credits. Where helpful, add a brief version or historical qualifier on screen. Do not invent a separate mandatory credit design.

## 6. Editorial boundaries

- Roast the language, its ecosystem, the design trade-offs, and developer habits—not a person's identity or inherent worth.
- Community stereotypes are comedic framing, not verified descriptions of all users.
- Distinguish hyperbole from literal technical claims through dialogue, context, or visual exaggeration.
- Do not misrepresent a language merely to make a punchline work.
- Avoid unsupported claims such as “this language is dead,” “this is the slowest language,” or “nobody uses it.” These may appear as obvious opinions or memes only when the context does not mislead.
- Include a legitimate counterpoint or reversal when needed for accuracy. Do not force an artificial defense if the technical criticism is sound.
- Prefer a specific pain point over generic jokes about programmers being stupid.

A useful comedy test: would a developer who loves the language recognize the joke, even if they disagree with the exaggeration?

## 7. Episode storytelling

Every completed episode must have a total runtime of 60–90 seconds, including any intro, credits, and outro. Target 75 seconds when no specific duration is requested. The following pacing model illustrates a 75-second episode; scale the middle beats to fit the selected runtime while keeping the hook immediate and the ending decisive.

| Beat | Approx. time | Creative objective |
| --- | --- | --- |
| Hook | 0–5s | An outrageous accusation, surprising code output, or immediate argument. No slow introduction. |
| Evidence | 5–20s | Establish the genuine quirk in plain language or a compact code example. |
| Escalation | 20–50s | Build two or three connected jokes using reactions, absurd metaphors, and visual contrast. |
| Reversal | 50–65s | TIR challenges the premise, adds missing context, or exposes a developer skill issue. |
| Punchline | 65–75s | Deliver a memorable unexpected comeback, reaction, or callback; finish decisively. |

For episodes closer to 90 seconds, expand the visual demonstration, add a connected verified roast angle, or develop a stronger comedic reversal. For episodes closer to 60 seconds, compress the middle beats without sacrificing factual context or the final punchline. Do not pad the script or accelerate dialogue unnaturally to meet the runtime. Verify the actual rendered video duration and revise if it falls outside 60–90 seconds.

### Writing rules

- Start with the funniest tension, not a definition of the language.
- Use short, speakable dialogue with distinct character voices.
- Make the explanation serve the joke rather than pausing comedy for a lecture.
- Escalate; do not merely repeat the same accusation in different words.
- Use specificity: a recognizable error, surprising API, or familiar development ritual is stronger than a generic insult.
- End with a punchline, not an educational summary or forced moral.
- Check the actual voiceover duration and leave room for reactions, pauses, and visual comprehension.
- Do not copy the same hook, formulaic comeback, or visual gag from previous episodes when episode history is available.

## 8. Motion and visual storytelling

Follow the existing BENTAR. visual system and production skills. The visual ideas below are series-specific storytelling guidance, not new mandatory design rules.

- Treat code, terminal errors, compiler messages, and diagrams as comedic props.
- Animate only the important tokens, values, or behavior. Do not put an entire code file on screen.
- Translate abstract developer pain into physical metaphors: bureaucratic paperwork, tangled cables, never-ending queues, dependency towers, or an overprotective security guard.
- Use character reactions, exaggerated scale, visual callbacks, and timing to land punchlines.
- Keep code readable and technically correct. Preserve meaningful whitespace, punctuation, and output.
- Clearly mark fictional or exaggerated output when it might otherwise be mistaken for a real demonstration.
- Synchronize animation, captions, audio, and dialogue. Avoid excessive visual noise that competes with a joke.
- Prefer clear, self-contained scenes over explaining everything with text overlays.

## 9. Example creative angles (illustrative, not pre-approved research)

These examples illustrate the intended style. Re-verify their technical premises for the actual episode; do not reuse them automatically.

| Episode | Possible angle | Original sample punchline |
| --- | --- | --- |
| NGOMONGIN PHP | Inconsistent argument ordering in selected standard-library APIs | “Nyari jarum di jerami aja standarnya beda-beda.” |
| NGOMONGIN JAVASCRIPT | Implicit coercion and surprising operator behavior | “Matematika di JavaScript itu berdasarkan perasaan.” |
| NGOMONGIN PYTHON | Environment and dependency management friction | “Bahasa paling gampang dipelajari. Sampai lo harus install dependency orang lain.” |
| NGOMONGIN RUST | Ownership, borrowing, and strict compiler checks | “Memory-nya aman. Kesehatan mental programmer-nya belum tentu.” |
| NGOMONGIN GO | Repetitive explicit error checks | “Programnya baru jalan lima baris, udah ditanya baik-baik aja tiga kali.” |
| NGOMONGIN SQL | A forgotten WHERE clause in a fictional sandbox | “Lupa satu WHERE, tiba-tiba perusahaan jadi startup lagi.” |

## 10. Production workflow and deliverables

When activated, execute the existing BENTAR. workflow with these additional series steps:

1. **Resolve context:** Read the canonical BENTAR. skill, character guidance, episode registry (if present), and relevant asset/output conventions. Resolve the language and any user overrides.
2. **Research:** Discover, verify, shortlist, and document material using Sections 4–5.
3. **Develop:** Choose the central roast angle, opening hook, escalation, reversal, punchline, and visual metaphors.
4. **Script:** Write timed TIR/RUSUH dialogue with scene-level visual and audio direction. Check pacing and factual alignment with the research note.
5. **Produce:** Use the existing production pipeline to build, animate, generate audio, compose, and render the episode. Reuse approved assets and existing tooling.
6. **Review:** Run the quality checks below. Correct material issues before marking the episode complete.
7. **Deliver:** Follow the project's established output conventions and report the episode artifacts, including research notes, script/storyboard, final video when rendered, and any unresolved limitations.

A normal NGOMONGIN trigger requests the complete production workflow, not just an outline. If the user explicitly requests only a brief, script, research, or storyboard, stop at that requested stage. If tools, assets, or rendering are unavailable, provide the completed stages and explain the blocker; never claim a video was produced when it was not.

## 11. Final quality gate

Before completion, verify:

- [ ] The title follows `NGOMONGIN <LANGUAGE>` and the episode focuses on one language.
- [ ] TIR and RUSUH are consistent with their canonical personalities.
- [ ] Research was performed before scripting, with source links and relevant versions recorded.
- [ ] Every material technical claim is supported; historical claims and community sentiment are framed correctly.
- [ ] Code demonstrations are verified, with execution status recorded honestly.
- [ ] The hook is immediate and the jokes escalate toward a distinct final punchline.
- [ ] The humor works for the intended developer audience without requiring extensive explanation.
- [ ] Dialogue, code, and motion cues are readable, natural, and synchronized.
- [ ] Actual rendered duration is between 60 and 90 seconds inclusive, including any intro, credits, and outro; verify the final video runtime.
- [ ] Canonical BENTAR. branding, credits, assets, rendering, and output requirements are satisfied.
- [ ] Deliverables exist and any remaining verification or production limitations are disclosed.

## 12. Agent instruction in one sentence

Given only a target programming language, autonomously discover what developers actually complain and joke about, verify the technical reality, turn it into original TIR–RUSUH comedy, and produce a complete BENTAR. episode using the existing project workflow.
