# BENTAR. — NGANTOR

> Series production guideline · v1.0
>
> **Tagline:** Kerjaannya sebentar. Dramanya seharian.

## 1. Activation

```text
/skill:bentar NGANTOR Printer macet
/skill:bentar NGANTOR Rapat lima menit — TIR + NOL, 60 detik
/skill:bentar NGANTOR Cuti sehari — storyboard only
```

`NGANTOR <office situation>` requests a complete BENTAR. cartoon skit, including production and render subject to the usual approvals and delivery gates. A few words are enough. If given just `NGANTOR`, choose a fresh, recognizable office problem. Check prior episodes when available; vary the pairing, solution and payoff. Do not ask for a script, jokes, blocking or animation instructions. Respect explicit overrides and stop at a narrower requested stage.

Use `NGANTOR — <short Indonesian title>` and a fresh `episodes/ngantor-<slug>/` folder. Follow existing numbering if present; never overwrite an episode. Record assumptions in the episode notes.

This guide supplements [SKILL.md](../../SKILL.md), not a new visual identity or rig profile. Keep the canonical cast, voices, art, tokens, permanent credit, voice-first timing, sound, HyperFrames and QA contracts. Default to **45 seconds including the end card, 1080×1920, 30 fps, legacy v1**. Cartoon acting is automatic for NGANTOR. Use the [cinematic profile](../ANIMATION_2_5D.md) only on explicit 2.5D requests.

## 2. Write a scene, not a discussion about work

The cast are coworkers in the same fictional office. Open on someone trying to **do** something: get one printout, leave on time, find a free meeting room. Give the other coworker a reasonable but incompatible goal. Their attempt to help should visibly change the situation. Let the audience spot the consequence just before the characters do.

- Pick one location, two players and one prop that changes state. Start with TIR + RUSUH for a shortcut gone wrong; choose another pair when the conflict calls for it. No host introduction, narrator, talking-head commentary or lesson after the laugh.
- Write short, playable lines in natural Indonesian (`gua/lu`). Give each line a job: stall, bargain, deny, warn, cover up. If a look or an action says it better, cut the line. Keep directions out of spoken text.
- Satirize habits, incentives and office rituals, not identities. Invent the workplace and its documents. Never expose real messages, names or employer details. Verify any real-world claims under the baseline; fictional office rules are not legal or HR advice.

| Coworker | What drives the scene | How the audience sees it |
| --- | --- | --- |
| TIR | Wants to finish properly; spots the flaw a little late | Eyes check the object, then the culprit. A small lean stops halfway. |
| NOL | Follows the instruction exactly, even when that defeats its purpose | One precise action, a short antenna response, then absolute stillness. |
| KOMA | Tries to spare someone embarrassment; asks the question nobody wants | Hand reaches out first; the body drifts after it, then hesitates. |
| RUSUH | Wants the quickest possible fix and commits before thinking | Winds up, acts in one fast arc, overshoots once and tries to look innocent. |

These are playing directions, not new jobs or permanent hierarchies. Either coworker can cause the disaster.

## 3. Block the comedy before writing all the lines

Use the existing beat sheet. For each beat add **intent → starting pose → action/contact → changed prop state → listener reaction → exit pose**. Sketch the ending first: what has happened to the object from frame one? The following times are planning marks, not speaker switches.

| Target | Beat | Example: *Printer macet* |
| --- | --- | --- |
| 0–3s | Cold open in motion | RUSUH is about to hit Print again. TIR: “Eh, jangan dipencet lagi!” |
| 3–10s | Establish the small, urgent task | Empty tray. TIR needs one poster for the pantry. RUSUH: “Dari tadi nggak keluar, Tir.” |
| 10–23s | Show a fix making things worse | While TIR checks the cable, RUSUH sneaks in more presses. The queue climbs behind TIR. |
| 23–34s | Reverse the situation | Cable clicks home. One sheet slides out. Both relax. A second sheet pushes the first off the tray. |
| 34–43s | Pay off the prop, then hold | Paper pours out. A sheet lands face up: **HEMAT KERTAS**. TIR looks at RUSUH. RUSUH slowly withdraws the hovering hand. No explanation. |
| 43–45s | Button | Canonical wordmark above the pile. “Satu lagi?” One last sheet slips into frame. |

Write a new gag each time. Other starting points: **Rapat lima menit** — NOL stops the timer every time TIR says “sebelum kita mulai”; **Cuti sehari** — KOMA tries to pass over one task, but each handover note unfolds into another task.

## 4. Make it move like a cartoon

**Stage a continuous performance.** Establish screen sides and eyelines in a shared shot. Use a few familiar flat paper landmarks (desk edge, printer, pantry door) to orient the viewer. Keep the working surface and consequences in the lower third, including the opening and end card. Protect faces, contact points, captions and the fixed badge. Cut closer for a discovery or a reaction, not each new speaker. Match prop position, grip, gaze and movement direction through the cut. No reset to neutral between lines.

**Animate pose to pose.** Block readable silhouettes for the intent, extreme and result. Add a breakdown pose on the curved path between them. Ease into the wind-up, accelerate toward contact, then let the trailing parts settle at different times. Carry weight with a lean or pivot around a planted base, not a vertical loop. Keep distinct rhythms: NOL can stop dead while a sheet keeps sliding. Fluid does not mean everything moves all the time.

**Example action score — one forbidden press**, in local frames at 30 fps. Adapt to the actual performance; do not loop this recipe.

| Frames | Acting and physical mechanics |
| --- | --- |
| 0–3 | RUSUH checks TIR with the eyes. The arm stays put. |
| 4–8 | Small backward tilt; the near arm draws away from the button two frames later. Keep the feet planted. |
| 9–12 | Swing the arm around the shoulder through an intermediate angle. Close the distance fastest just before impact. |
| 13–15 | Hand meets the button. Depress it with the hand; increment the queue once. No gap, sliding or pass-through. |
| 16–22 | Release together, then separate. The arm rebounds once and settles. TIR's pupils catch the movement before the head turns. |
| 23–35 | Hold the caught-in-the-act pose. Let the audience read the queue while both mouths are quiet. |

**Rig within the baseline.** Inline the episode's SVG copies and use scoped wrappers and deliberate pivots per [CHARACTERS.md](../CHARACTERS.md). For the press, `rusuh-arm-l` pivots near `(75,219)` in the v1 viewBox; stage the button within the existing hand's arc. Move the prop or reframe rather than stretching an arm. Keep head and facial siblings together; blink TIR's `tir-pupils`, never the glasses. Keep KOMA's shadow grounded. Suggest compression with poses and timing, not distorted outlines, extra joints, costumes or redrawn faces.

**Time the listener.** Give the listener a change of thought before the reply. Overlap gaze, gesture and prop motion across dialogue turns, not competing mouth animation. Reserve a deliberate silent reaction for the reveal. Use the signature Bentar beat at the moment the situation changes meaning; do not freeze speech or cover the gag with a title. Prefer a motivated contact cue and a pause to constant effects.

## 5. Produce and verify

1. Record the premise, pair, stage geography and acting beats with the [usual brief](../../examples/brief.md). Plan gaps for physical business in the dialogue. Follow [VOICE.md](../../VOICE.md) and [AUDIO.md](../../AUDIO.md); retime to the validated take, reviewed captions and measured mouth data. Don't speed up speech to fit a gag.
2. Build on the paused, seekable HyperFrames timeline per [MOTION.md](../MOTION.md). Key the action, prop response and recovery explicitly. Represent changes such as the queue as absolute states at known times, not counters incremented by playback callbacks. Keep camera and credit out of actor motion.
3. Apply the normal production and delivery gates. In addition, record these checks in episode QA notes, fix failures and recheck:
   - **Silent read:** With sound and captions off, can a viewer see the goal, the mistake and its consequence? At least one physical gag and one listener reaction must carry story without dialogue. If the scene still works as two static portraits, reblock it.
   - **Motion:** Watch at normal speed for rhythm and step through anticipation, contact, release and settle. Check hand contact, planted feet or shadow, attached facial layers, eyelines and continuity across cuts. Reject whole-character bobbing as a substitute for acting.
   - **Seek:** Sample before, at and after the key contact, then seek back from the payoff. The same frame must reproduce the same pose, prop state and count. Verify the final hold reads at phone size with captions restored.

Report the actual deliverables and any blockers under the BENTAR. workflow. A storyboard or unverified preview is not a finished episode.
