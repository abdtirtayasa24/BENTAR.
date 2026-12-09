"""Assemble the silent owner-review fixture using already installed GSAP."""
import argparse
import hashlib
from pathlib import Path
from shutil import copyfile

from check_cinematic import SKILL, load, load_rigs, validate_shots

FIXTURE = SKILL / 'examples/2.5d-proof'


def build(output, gsap):
    rigs = load_rigs()
    plan = load(FIXTURE / 'shots.json')
    validate_shots(plan, rigs)
    if not gsap.is_file() or b'GreenSock' not in gsap.read_bytes()[:2048]:
        raise ValueError('--gsap must be an existing GSAP distribution file')
    if output.resolve().is_relative_to(SKILL):
        raise ValueError('Build outside the installed skill directory')
    output.mkdir(parents=True, exist_ok=False)
    local_files = ('assets/tokens.css', 'assets/fonts/space-grotesk-latin.woff2',
                   'assets/fonts/OFL-Space-Grotesk.txt', 'components/credit.css',
                   'components/stage-2.5d.css', 'components/actor-rig.js',
                   'components/acting-2.5d.js', 'components/cinematic-camera.js')
    for file in local_files:
        destination = output / file
        destination.parent.mkdir(parents=True, exist_ok=True)
        copyfile(SKILL / file, destination)
    for file in ('proof.js', 'proof.css', 'shots.json'):
        copyfile(FIXTURE / file, output / file)
    (output / 'assets/vendor').mkdir()
    copyfile(gsap, output / 'assets/vendor/gsap.min.js')
    (output / 'assets/vendor/SHA256.txt').write_text(f'{hashlib.sha256(gsap.read_bytes()).hexdigest()}  gsap.min.js\n', encoding='ascii')
    templates = []
    for actor in load(SKILL / 'characters.json')['characters']:
        key = actor['id']
        markup = (SKILL / actor['svg']).read_text(encoding='utf-8').strip()
        templates.append(f'<template id="art-{key}" data-actor="{key}">{markup}</template>')
    duration = str(plan['duration_s'])
    credit = (SKILL / 'components/credit.html').read_text(encoding='utf-8').strip()
    values = {'__RIG_TEMPLATES__': '\n'.join(templates),
              '__RIG_REGISTRY__': (SKILL / 'rigs.v2.json').read_text(encoding='utf-8'),
              '__SHOT_PLAN__': (FIXTURE / 'shots.json').read_text(encoding='utf-8'),
              '__DURATION__': duration,
              '__CREDIT__': credit.replace('__ROOT_DURATION__', duration).replace('__GRAPHICS_TRACK__', '3')}
    for file in ('index', 'cast'):
        html = (FIXTURE / f'{file}.template.html').read_text(encoding='utf-8')
        for marker, value in values.items():
            html = html.replace(marker, value)
        (output / f'{file}.html').write_text(html, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--gsap', required=True, type=Path)
    args = parser.parse_args()
    try:
        build(args.output, args.gsap)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'FAIL: {exc}\n')
    print(f'Built silent preview: {args.output}')


if __name__ == '__main__':
    main()
