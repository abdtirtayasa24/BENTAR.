(() => {
  const plan = JSON.parse(document.querySelector('#shot-plan').textContent);
  const {actors} = JSON.parse(document.querySelector('#rig-registry').textContent);
  const world = document.querySelector('#world');
  const timelines = window.__timelines ??= {};
  const tl = gsap.timeline({paused: true});
  const cast = Object.fromEntries([...world.querySelectorAll('[data-cast]')].map(host => {
    const actor = host.dataset.cast;
    return [actor, BentarRig.mount(host, document.getElementById(`art-${actor}`), actors[actor], document.getElementById(`shadow-${actor}`))];
  }));
  const depth = new Set([...world.querySelectorAll('[data-depth]')].map(layer => layer.dataset.depth));
  for (const shot of plan.shots) {
    if (shot.depth_layers.some(layer => !depth.has(layer))) throw new Error(`Unavailable depth layer in ${shot.id}`);
    BentarCamera.author(tl, world, shot);
    for (const cue of shot.action_cues) BentarActing.author(tl, cast[cue.actor], cue, shot.start_s, shot.prop_interaction);
    if (shot.prop_interaction) {
      const at = shot.start_s + shot.prop_interaction.at_s;
      tl.to('#button > i', {y: 8, duration: .07}, at);
      tl.to('#button > i', {y: 0, duration: .28, ease: 'power2.out'}, at + .22);
      tl.set('.machine-led', {backgroundColor: '#c8f560'}, at + .12);
      tl.to('#receipt', {scaleY: 1, duration: .64, ease: 'power2.out'}, at + .42);
    }
  }
  tl.set({}, {}, plan.duration_s); // Preserve the intentional final hold.
  timelines['bentar-cinematic-proof'] = tl;
})();
