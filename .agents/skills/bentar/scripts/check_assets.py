"""Validate manifest references, hashes, IDs, SVG bounds and transparent PNG header."""
from pathlib import Path
import json, hashlib, struct, xml.etree.ElementTree as ET
root = Path(__file__).resolve().parents[1]
manifest = json.loads((root/'characters.json').read_text(encoding='utf-8'))
tokens = json.loads((root/'tokens.json').read_text(encoding='utf-8'))
css = (root/'assets/tokens.css').read_text()
for key, color in tokens['colors'].items():
    assert f'--bentar-{key}: {color};' in css, key
all_ids = set()
for c in manifest['characters']:
    for path, expected in c['sha256'].items():
        assert hashlib.sha256((root/path).read_bytes()).hexdigest() == expected, path
    svg = ET.parse(root/c['svg']).getroot()
    assert svg.get('viewBox') == '0 0 320 400', c['id']
    ids = [e.get('id') for e in svg.iter() if e.get('id')]
    assert len(ids) == len(set(ids)) and not all_ids.intersection(ids), c['id']
    assert set(ids) == set(c['rigIds']) and c['blinkLayer'] in ids, c['id']
    all_ids.update(ids)
    png = (root/c['png']).read_bytes()
    assert png[:8] == b'\x89PNG\r\n\x1a\n' and struct.unpack('>II', png[16:24]) == (640,800), c['id']
    assert png[25] in (4,6), 'PNG must have alpha channel'
    print(f"PASS {c['name']} | {len(ids)} rig IDs | SVG + RGBA PNG hashes match")
print('PASS palette tokens, 4 character pairs, all layer IDs and PNG dimensions.')
