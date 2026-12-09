/* One finite action at a time per actor. Mouth stays owned by reviewed speech. */
window.BentarActing = (() => {
  const poses = {
    neutral: {}, listen: {head: 4, gaze: 3}, think: {head: -7, gaze: 4, right: -14},
    explain: {head: 4, gaze: 4, right: -64}, point: {head: 5, gaze: 4, right: -48},
    agree: {head: 7}, skeptical: {head: -7, gaze: -4, brow: -4},
    surprised: {head: 9, gaze: 3, brow: -7, left: 13, right: -12},
    react: {head: -9, gaze: -4, brow: -5, right: 28},
  };
  const clamp = (value, limit) => Math.max(-limit, Math.min(limit, value));

  function pose(tl, rig, values, at, span) {
    for (const channel of ['head', 'left', 'right']) {
      const desired = values[channel] ?? 0;
      BentarRig.joint(tl, rig, channel, clamp(desired, rig.spec.joints[channel][2]), span, at);
    }
    tl.to(rig.gaze, {x: values.gaze ?? 0, duration: span, ease: 'power2.out'}, at);
    if (rig.brows) tl.to(rig.brows, {y: values.brow ?? 0, duration: span, ease: 'power2.out'}, at);
  }

  function jump(tl, rig, at, duration) {
    const {lift, shadow} = rig;
    const beat = (phase, vars, span, ease, target = lift) => tl.to(target, {...vars, duration: span * duration, ease}, at + phase * duration);
    // Squash about the measured floor, not the bottom of the SVG viewBox.
    gsap.set(lift, {transformOrigin: `50% ${rig.spec.floor / 4}%`});
    beat(0, {scaleY: .91}, .2, 'power2.in');
    beat(.2, {y: -145, scaleY: 1}, .26, 'power2.out');
    beat(.46, {y: 0}, .25, 'power2.in');
    beat(.71, {scaleY: .93}, .08, 'power2.out');
    beat(.79, {scaleY: 1}, .21, 'power2.out');
    beat(.2, {scale: 1.28, opacity: .38}, .26, 'power2.out', shadow);
    beat(.46, {scale: 1, opacity: 1}, .25, 'power2.in', shadow);
    pose(tl, rig, {head: -5, left: 32, right: -22, brow: -5}, at + .12 * duration, .26 * duration);
    pose(tl, rig, {}, at + .7 * duration, .3 * duration);
  }

  function author(tl, rig, cue, shotStart, contact) {
    const at = shotStart + cue.at_s;
    const d = cue.duration_s;
    if (cue.action === 'jump') return jump(tl, rig, at, d);
    if (cue.action === 'hover') {
      tl.to(rig.lift, {y: -38, duration: d / 2, ease: 'sine.inOut'}, at);
      tl.to(rig.shadow, {opacity: .58, scale: 1.14, duration: d / 2, ease: 'sine.inOut'}, at);
      tl.to(rig.lift, {y: 0, duration: d / 2, ease: 'sine.inOut'}, at + d / 2);
      tl.to(rig.shadow, {opacity: 1, scale: 1, duration: d / 2, ease: 'sine.inOut'}, at + d / 2);
      return;
    }
    if (cue.action === 'press') {
      if (!contact || contact.actor !== rig.cast || contact.contact !== 'left') throw new Error('Missing left-hand press contact');
      const hit = shotStart + contact.at_s;
      const reach = hit - at;
      if (reach <= 0 || hit >= at + d) throw new Error('Contact must occur during the reach');
      tl.to(rig.gaze, {x: -4, duration: reach * .33}, at);
      BentarRig.joint(tl, rig, 'left', 55, reach * .8, at + reach * .2);
      BentarRig.joint(tl, rig, 'left', 0, (at + d - hit) * .75, hit + (at + d - hit) * .25);
      tl.to(rig.gaze, {x: 0, duration: (at + d - hit) * .75}, hit + (at + d - hit) * .25);
      return;
    }
    if (cue.action === 'enter' || cue.action === 'exit') {
      // An entrance/exit uses a two-foot hop, not a fake walk with sliding feet.
      const direction = cue.action === 'enter' ? -1 : 1;
      const from = direction < 0 ? -180 : 0;
      const to = direction < 0 ? 0 : 180;
      const jumpAt = at + d * .2;
      const travel = d * .51;
      jump(tl, rig, at, d);
      tl.fromTo([rig.lift, rig.shadow], {x: from}, {x: to, duration: travel, immediateRender: false, ease: 'none'}, jumpAt);
      if (direction < 0) tl.set([rig.lift, rig.shadow], {x: from}, at);
      return;
    }
    const values = poses[cue.action];
    if (!values) throw new Error(`Unknown action: ${cue.action}`);
    const anticipation = cue.action === 'neutral' ? {} : {head: -(values.head ?? 3) * .35};
    pose(tl, rig, anticipation, at, d * .13);
    pose(tl, rig, values, at + d * .13, d * .23);
    if (cue.action === 'react') {
      pose(tl, rig, {head: 7, gaze: 4}, at + d * .45, d * .14);
      pose(tl, rig, values, at + d * .59, d * .14);
    }
    pose(tl, rig, {}, at + d * .78, d * .22);
  }

  return {author};
})();
