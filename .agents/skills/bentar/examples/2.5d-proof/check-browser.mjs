/* Local-only proof regression; pass installed Puppeteer entry and Chrome executable. */
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import {mkdir, writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const [proof, puppeteerEntry, executablePath] = process.argv.slice(2);
if (!proof || !puppeteerEntry || !executablePath) throw new Error('Usage: node check-browser.mjs PROOF PUPPETEER_ENTRY CHROME');
const {default: puppeteer} = await import(pathToFileURL(resolve(puppeteerEntry)).href);
const browser = await puppeteer.launch({executablePath, headless: true, args: ['--disable-background-networking', '--disable-lcd-text', '--disable-gpu-compositing']});
const issues = [];
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const decode = image => execFileSync('ffmpeg', ['-v', 'error', '-f', 'png_pipe', '-i', 'pipe:0',
  '-f', 'rawvideo', '-pix_fmt', 'rgb24', 'pipe:1'], {input: image, maxBuffer: 8 * 1024 ** 2});
const qa = resolve(proof, 'qa');
await mkdir(qa, {recursive: true});

try {
  const page = await browser.newPage();
  page.on('pageerror', error => issues.push(error.message));
  page.on('console', message => { if (message.type() === 'error') issues.push(message.text()); });
  await page.setRequestInterception(true);
  page.on('request', request => {
    if (request.url().startsWith('file:') || request.url().startsWith('data:')) void request.continue();
    else { issues.push(`Nonlocal request: ${request.url()}`); void request.abort(); }
  });
  await page.setViewport({width: 1080, height: 1920, deviceScaleFactor: 1});
  await page.goto(pathToFileURL(resolve(proof, 'index.html')).href);
  await page.evaluate(() => document.fonts.ready);
  const frames = [0, 42, 149, 150, 178, 199, 234, 270, 299, 300, 336, 449];
  const orders = [frames, [...frames].reverse(), [234, 0, 449, 178, 300, 42, 299, 336, 150, 270, 149, 199]];
  const baseline = new Map();
  const badge = new Set();
  const states = {};
  const rasterDifferences = [];
  for (const [pass, order] of orders.entries()) {
    for (const frame of order) {
      const state = await page.evaluate(frame => {
        window.__timelines['bentar-cinematic-proof'].seek(frame / 30);
        const rect = selector => {
          const {x, y, width, height} = document.querySelector(selector).getBoundingClientRect();
          return [x, y, width, height];
        };
        const transform = selector => getComputedStyle(document.querySelector(selector)).transform;
        const font = [...document.fonts].some(font => font.family.includes('Space Grotesk') && font.status === 'loaded');
        return {credit: rect('.bentar-credit__badge'), caption: rect('#proof-caption'), wall: rect('.bay'),
          foreground: rect('.crate'), lift: rect('#proof-rusuh .bentar-actor__lift'), shadow: rect('#shadow-rusuh'),
          button: rect('#button'), hand: rect('#proof-rusuh [data-grip="left"]'), arm: transform('#proof-tir--tir-arm-r'),
          receipt: transform('#receipt'), liftY: Number(gsap.getProperty('#proof-rusuh .bentar-actor__lift', 'y')), font};
      }, frame);
      await page.evaluate(() => new Promise(requestAnimationFrame));
      const image = await page.screenshot(pass === 0
        ? {path: resolve(qa, `frame-${frame}.png`)} : {});
      if (pass === 0) {
        states[frame] = state;
        baseline.set(frame, {hash: hash(image), image});
        badge.add(hash(await page.screenshot({clip: {x: 320, y: 52, width: 440, height: 44}})));
      } else {
        assert.deepEqual(state, states[frame], `Non-deterministic geometry at frame ${frame}, pass ${pass}`);
        const reference = baseline.get(frame);
        if (hash(image) !== reference.hash) {
          const a = decode(reference.image), b = decode(image);
          let changed = 0, max = 0;
          for (let i = 0; i < a.length; i++) {
            const delta = Math.abs(a[i] - b[i]);
            if (delta > 0) changed++;
            if (delta > max) max = delta;
          }
          rasterDifferences.push({frame, pass, changedChannels: changed, max});
          // Chrome can re-rasterize the same subpixel vector edges on a new compositor path.
          assert.ok(changed < a.length * .001 && max <= 8, `Raster drift at frame ${frame}: ${changed} channels, max ${max}`);
        }
      }
    }
  }
  const center = ([x, y, w, h]) => [x + w / 2, y + h / 2];
  const [cx, cy, w, h] = states[0].credit;
  assert.equal(Math.round(cx + w / 2), 540);
  assert.equal(cy, 48);
  assert.equal(h, 52);
  assert.equal(badge.size, 1, 'Credit pixels moved or changed');
  for (const state of Object.values(states)) {
    assert.ok(state.font);
    assert.deepEqual(state.credit, states[0].credit);
    assert.deepEqual(state.caption, states[0].caption);
  }
  const delta = layer => center(states[149][layer])[0] - center(states[0][layer])[0];
  assert.ok(Math.abs(delta('wall') - delta('foreground')) > 15, 'Depth layers must travel differently');
  assert.notEqual(states[42].arm, states[0].arm, 'TIR needs an articulated gesture');
  assert.notEqual(states[234].receipt, states[270].receipt, 'Machine should issue receipt after contact');
  assert.ok(center(states[178].lift)[1] < center(states[199].lift)[1] - 70, 'Airborne pose must visibly lift');
  assert.ok(states[178].liftY < -115);
  assert.equal(states[199].liftY, 0, 'RUSUH must land on the original floor before contact');
  const hand = center(states[234].hand);
  const button = center(states[234].button);
  const distance = Math.hypot(hand[0] - button[0], hand[1] - button[1]);
  assert.ok(distance < 22, `Press misses the button (${distance.toFixed(1)} px)`);
  await page.setViewport({width:1080, height:1500, deviceScaleFactor:1});
  await page.goto(pathToFileURL(resolve(proof, 'cast.html')).href);
  await page.evaluate(() => document.fonts.ready);
  const cast = await page.evaluate(() => {
    const ids = [...document.querySelectorAll('[id]')].map(node => node.id);
    const rect = selector => document.querySelector(selector).getBoundingClientRect();
    const glasses = document.querySelector('#tir-pose--tir-glasses');
    const head = document.querySelector('#tir-pose--tir-head');
    const shadows = document.getElementById('koma-pose').parentNode.querySelectorAll('.bentar-shadow');
    return {instances: document.querySelectorAll('.bentar-actor svg').length, unique: new Set(ids).size === ids.length,
      faceTogether: head.parentNode.contains(glasses), glassesTransform: glasses.getAttribute('transform'),
      hover: rect('#koma-neutral').y - rect('#koma-pose svg').y,
      shadowOffset: Math.abs(shadows[0].getBoundingClientRect().y - shadows[1].getBoundingClientRect().y),
      feet: Boolean(document.querySelector('#koma-pose--koma-legs'))};
  });
  assert.equal(cast.instances, 8);
  assert.ok(cast.unique && cast.faceTogether && cast.glassesTransform === null && !cast.feet);
  assert.ok(cast.hover > 32 && cast.shadowOffset < 3, 'KOMA shadow must not follow the body');
  assert.deepEqual(issues, [], 'Browser errors or nonlocal assets');
  await page.screenshot({path: resolve(qa, 'cast-approval.png')});
  await writeFile(resolve(qa, 'seek-results.json'), JSON.stringify({frames, orders, sha256: Object.fromEntries([...baseline].map(([frame, result]) => [frame, result.hash])), rasterDifferences,
    badgeSha256: [...badge][0], contactDistancePx: distance, states, cast}, null, 2));
  console.log(`PASS: ${frames.length} frames × ${orders.length} seek orders, fixed screen overlays, hand contact ${distance.toFixed(1)}px, eight cast mounts`);
} finally {
  await browser.close();
}
