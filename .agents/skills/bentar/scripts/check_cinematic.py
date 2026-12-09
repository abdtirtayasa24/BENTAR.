"""Offline validation for preview rigs, shot coverage and cue references."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]
ACTIONS = {'neutral', 'listen', 'think', 'explain', 'point', 'agree', 'skeptical',
           'surprised', 'react', 'jump', 'hover', 'press', 'enter', 'exit'}
SIZES = {'wide', 'medium', 'reaction', 'insert', 'two-shot', 'over-shoulder'}


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def load_rigs(skill=SKILL):
    rigs = load(skill / 'rigs.v2.json')
    cast = load(skill / 'characters.json')['characters']
    require(rigs['status'] in ('preview-only', 'approved') and rigs['view'] == 'front', 'Invalid rig status/view')
    require(set(rigs['actors']) == {actor['id'] for actor in cast}, 'Rig cast must match canonical cast')
    for actor in cast:
        name = actor['id']
        rig = rigs['actors'][name]
        source = (skill / actor['svg']).read_bytes()
        require(hashlib.sha256(source).hexdigest() == actor['sha256'][actor['svg']] == rig['source_sha256'],
                f'{name}: source hash changed')
        svg = ET.fromstring(source)
        elements = {node.get('id'): node for node in svg.iter() if node.get('id')}
        parents = {child: parent for parent in svg.iter() for child in parent}
        layers = rig['source_layers']
        require({f'{name}-{layer}' for layer in layers.values()} == set(elements), f'{name}: layer map mismatch')
        head = rig['head_layers']
        require(len(head) == len(set(head)) and set(head) <= layers.keys() - {'root', 'legs', 'shadow'},
                f'{name}: invalid face assembly')
        root = elements[f'{name}-root']
        require('mouth' in head and 'gaze' in head and (name != 'tir' or 'glasses' in head), f'{name}: incomplete face')
        require(all(parents.get(elements[f'{name}-{layers[key]}']) is root or
                    parents[elements[f'{name}-{layers[key]}']].get('id') in {f'{name}-{layers[k]}' for k in head}
                    for key in head), f'{name}: unsupported source hierarchy')
        require(set(rig['joints']) == {'head', 'left', 'right'}, f'{name}: incomplete joints')
        for x, y, limit in rig['joints'].values():
            require(all(map(finite, (x, y, limit))) and 0 <= x <= 320 and 0 <= y <= 400 and 0 < limit <= 90,
                    f'{name}: invalid joint pivot or limit')
        require(finite(rig['floor']) and 0 < rig['floor'] <= 400, f'{name}: floor anchor outside viewBox')
        for hand, (x, y) in rig.get('contacts', {}).items():
            require(hand in ('left', 'right') and all(map(finite, (x, y))) and 0 <= x <= 320 and 0 <= y <= 400,
                    f'{name}: invalid prop contact anchor')
        require(rig['gait'] == ('hover' if name == 'koma' else 'grounded'), f'{name}: incorrect gait')
        if name == 'koma':
            require('legs' not in layers and 'shadow' in layers, 'KOMA must float above an independent shadow')
    return rigs


def validate_shots(plan, rigs, timeline=None, audio_plan=None, *, production=False):
    require(not production or rigs['status'] == 'approved', 'Rig version is preview-only')
    require(plan['schema_version'] == 1 and plan['rig_version'] == rigs['version'], 'Unsupported shot/rig version')
    fps = plan['fps']
    require(type(fps) is int and 1 <= fps <= 120, 'Invalid fps')

    def frames(seconds):
        require(finite(seconds) and seconds >= 0, 'Time must be finite and nonnegative')
        count = round(seconds * fps)
        require(abs(seconds * fps - count) < 1e-6, 'Authored time must land on a frame boundary')
        return count

    duration = frames(plan['duration_s'])
    speech = plan['speech']
    require(speech == 'silent' or speech == 'measured' and timeline is not None, 'Measured speech requires its timeline')
    turns = {turn['id']: turn for turn in (timeline or {}).get('turns', [])}
    if speech == 'measured':
        rate = timeline['sample_rate']
        require(type(rate) is int and rate > 0 and bool(turns) and
                timeline['total_samples'] / rate <= plan['duration_s'] + 1e-7 and
                all(0 <= turn['start_sample'] < turn['end_sample'] <= timeline['total_samples'] for turn in turns.values()),
                'Root duration must contain the complete measured voice package')
    audio_ids = {cue['id'] for cue in (audio_plan or {}).get('cues', [])}
    cursor = 0
    shot_ids = set()
    for shot in plan['shots']:
        name = shot['id']
        length = frames(shot['duration_s'])
        require(name and name not in shot_ids and shot['shot_size'] in SIZES, f'{name}: invalid shot ID/size')
        require(length > 0 and frames(shot['start_s']) == cursor, f'{name}: gap, overlap or empty shot')
        shot_ids.add(name)
        cursor += length
        actors = shot['actors']
        layers = shot['depth_layers']
        require(len(actors) == len(set(actors)) and set(actors) <= rigs['actors'].keys(), f'{name}: invalid cast')
        require(layers and len(layers) == len(set(layers)), f'{name}: depth layers must be unique')
        require(shot['continuity_notes'] and (len(actors) < 2 or shot['listener_reaction']), f'{name}: missing acting/continuity notes')
        camera = shot['camera']
        keys = [frames(key['at_s']) for key in camera]
        require(keys and keys[0] == 0 and keys[-1] < length and keys == sorted(set(keys)), f'{name}: camera must reset at cut; keys must be ordered and within shot')
        for key in camera:
            require(all(finite(key[k]) for k in ('x', 'y', 'scale')) and 0 < key['scale'] <= 2, f'{name}: invalid camera transform')
        windows = {}
        for cue in shot['action_cues']:
            actor, action = cue['actor'], cue['action']
            start, span = frames(cue['at_s']), frames(cue['duration_s'])
            require(actor in actors and action in ACTIONS and span > 0 and start + span <= length, f'{name}: invalid acting cue')
            require(action != 'hover' or rigs['actors'][actor]['gait'] == 'hover', f'{name}: hover is only for KOMA')
            require(action not in ('jump', 'enter', 'exit') or rigs['actors'][actor]['gait'] == 'grounded', f'{name}: use hover for KOMA')
            require(not any(start < end and before < start + span for before, end in windows.get(actor, ())),
                    f'{name}: overlapping acting channels for {actor}')
            windows.setdefault(actor, []).append((start, start + span))
            if 'turn_id' in cue:
                turn = turns.get(cue['turn_id']) if speech == 'measured' else None
                position = shot['start_s'] + cue['at_s']
                require(turn and turn['speaker'].lower() == actor and turn['start_sample']/rate - 1/fps <= position <= turn['end_sample']/rate + 1/fps,
                        f'{name}: acting cue does not reference its measured speaker/turn')
        prop = shot['prop_interaction']
        presses = [cue for cue in shot['action_cues'] if cue['action'] == 'press']
        require(len(presses) == int(prop is not None), f'{name}: a press needs exactly one prop interaction')
        if prop is not None:
            when = frames(prop['at_s'])
            actor = prop['actor']
            press = presses[0]
            require(prop['prop'] and actor == press['actor'] and
                    prop['contact'] == 'left' and 'left' in rigs['actors'][actor].get('contacts', {}) and
                    frames(press['at_s']) < when < frames(press['at_s'] + press['duration_s']),
                    f'{name}: unbound left-hand prop contact')
        require(set(shot['audio_cue_ids']) <= audio_ids, f'{name}: missing audio cues')
    require(cursor == duration and duration > 0, 'Shots must cover the complete root')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('shots', nargs='?', type=Path)
    parser.add_argument('--timeline', type=Path)
    parser.add_argument('--audio-plan', type=Path)
    parser.add_argument('--production', action='store_true')
    args = parser.parse_args()
    try:
        rigs = load_rigs()
        require(not args.production or rigs['status'] == 'approved', 'Rig version is preview-only')
        if args.shots:
            validate_shots(load(args.shots), rigs, load(args.timeline) if args.timeline else None,
                           load(args.audio_plan) if args.audio_plan else None, production=args.production)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ET.ParseError) as exc:
        parser.exit(1, f'FAIL: {exc}\n')
    print(f'PASS: {rigs["version"]} rig integrity' + (' and shot timing/references' if args.shots else ''))


if __name__ == '__main__':
    main()
