/* Preview v2 derives its topology from unchanged local SVGs. No replacement art. */
window.BentarRig = (() => {
  const ns = 'http://www.w3.org/2000/svg';

  function mount(host, template, spec, shadow) {
    if (!host.id || host.querySelector('svg')) throw new Error('Use a unique, empty actor host');
    const svg = template.content.querySelector('svg').cloneNode(true);
    const source = new Map([...svg.querySelectorAll('[id]')].map(node => [node.id, node]));
    const ids = new Map([...source.keys()].map(id => [id, `${host.id}--${id}`]));
    for (const node of [svg, ...svg.querySelectorAll('*')]) {
      for (const attr of [...node.attributes]) {
        let value = attr.value;
        if (attr.name === 'id') value = ids.get(value);
        if (attr.localName === 'href' && value.startsWith('#')) value = `#${ids.get(value.slice(1)) ?? value.slice(1)}`;
        value = value.replace(/url\(\s*#([^\s)]+)\s*\)/g, (match, id) => ids.has(id) ? `url(#${ids.get(id)})` : match);
        if (['aria-labelledby', 'aria-describedby'].includes(attr.name)) value = value.split(/\s+/).map(id => ids.get(id) ?? id).join(' ');
        if (attr.value !== value) attr.value = value;
      }
    }
    const cast = template.dataset.actor;
    const layers = Object.fromEntries(Object.entries(spec.source_layers).map(([key, id]) => [key, source.get(`${cast}-${id}`)]));
    if (Object.values(layers).some(node => !node)) throw new Error(`Incomplete ${cast} layer map`);
    const head = document.createElementNS(ns, 'g');
    const topLayers = spec.head_layers.map(key => layers[key]).filter(node => node.parentNode === layers.root);
    topLayers[0].before(head);
    head.append(...topLayers);
    layers.shadow?.remove(); // A separate stage-plane shadow does not follow the hover body.
    const lift = document.createElement('div');
    lift.className = 'bentar-actor__lift';
    lift.append(svg);
    host.append(lift);
    const width = host.offsetWidth;
    const floor = Number(host.dataset.floor);
    if (!width || !Number.isFinite(floor) || !shadow) throw new Error('Actor needs a width, floor and separate shadow');
    host.style.top = `${floor - spec.floor * width / 320}px`;
    shadow.style.top = `${floor - width * .0475}px`;
    shadow.style.left = `${host.offsetLeft + width * .195}px`;
    shadow.style.setProperty('--actor-width', `${width}px`);
    const nodes = {head, left: layers.left, right: layers.right};
    for (const [joint, [x, y]] of Object.entries(spec.joints)) gsap.set(nodes[joint], {svgOrigin: `${x} ${y}`});
    for (const [hand, [x, y]] of Object.entries(spec.contacts ?? {})) {
      const marker = document.createElementNS(ns, 'circle');
      for (const [key, value] of Object.entries({cx: x, cy: y, r: 1, opacity: 0, 'data-grip': hand})) marker.setAttribute(key, value);
      nodes[hand].append(marker);
    }
    return {cast, spec, host, lift, shadow, mouth: layers.mouth, gaze: layers.gaze, brows: layers.brows, nodes};
  }

  function joint(tl, rig, channel, degrees, duration, at, ease = 'power2.inOut') {
    const [, , limit] = rig.spec.joints[channel];
    if (!Number.isFinite(degrees) || Math.abs(degrees) > limit) throw new Error(`${rig.cast}.${channel}: outside pivot limit`);
    tl.to(rig.nodes[channel], {rotation: degrees, duration, ease}, at);
  }

  return {mount, joint};
})();
