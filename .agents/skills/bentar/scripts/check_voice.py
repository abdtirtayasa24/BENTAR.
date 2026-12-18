"""Validate generated voice package against its own manifest and exact sample boundaries."""
import argparse
import hashlib
import json
from pathlib import Path
from generate_speech import approval_episode, approved_registry, read_json, reference_path
from voice_audio import decode_wav, RATE


def check(folder, allow_mock=False, *, allow_alternate=False):
    folder=Path(folder); m=json.loads((folder/'timeline.json').read_text(encoding='utf-8'))
    assert allow_mock or not m['mock'], 'Test tones cannot be published.'
    provider = m.get('provider')
    alternate = m.get('voice_status') == 'alternate' or (provider == 'openrouter' and m.get('voice_status') != 'approved')
    assert allow_alternate or not alternate, 'Alternate voices are not approved; use --allow-alternate for preview QA only.'
    if provider == 'openrouter' and not alternate:
        snapshot = read_json(folder/'voices.snapshot.json')
        scope = approval_episode(snapshot, m['episode_id'])
        registry = approved_registry(provider, m['model'], scope)
        assert (registry and registry.get('status') == 'approved' and m['model'] == registry['model']
                and snapshot == registry), 'Expected the approved OpenRouter registry.'
        for turn in m['turns']:
            speaker = turn['speaker']
            profile = registry['characters'].get(speaker, {})
            assert (turn['voice'] == profile.get('voice') and turn['identity'] == profile.get('identity')
                    and turn.get('voice_reference') == reference_path(provider, speaker, m['model'], scope)), 'Turn does not match the approved OpenRouter voice.'
    data=(folder/'voiceover.wav').read_bytes(); track=decode_wav(data)
    assert hashlib.sha256(data).hexdigest()==m['audio_sha256']
    assert len(track)==m['total_samples'] and abs(len(track)/RATE-m['duration_seconds'])<1e-6
    last=0; turns={}
    for t in m['turns']:
        s,e=t['start_sample'],t['end_sample']; assert last<=s<e<=len(track)
        assert abs(s/RATE-t['start'])<1e-6 and abs(e/RATE-t['end'])<1e-6
        b=(folder/t['file']).read_bytes(); assert hashlib.sha256(b).hexdigest()==t['sha256']; assert track[s:e]==decode_wav(b)
        assert all(x==0 for x in track[last:s]); last=e; turns[t['id']]=t
    assert all(x==0 for x in track[last:])
    caps=json.loads((folder/'captions.json').read_text(encoding='utf-8')); assert caps['mock']==m['mock']
    last=0
    for c in caps['cues']:
        t=turns[c['turn_id']]; assert c['speaker']==t['speaker'] and last<=c['start']<c['end']<=t['end'] and t['start']<=c['start']; last=c['end']
    for id,t in turns.items():
        text=' '.join(c['text'] for c in caps['cues'] if c['turn_id']==id); assert text==' '.join(t['text'].split())
    assert (folder/'captions.srt').is_file() and (folder/'captions.vtt').is_file()
    mouth=json.loads((folder/'mouth.json').read_text(encoding='utf-8')); assert mouth['mock']==m['mock']
    assert len(mouth['turns'])==len(turns)
    for v in mouth['turns']:
        t=turns[v['turn_id']]; assert v['speaker']==t['speaker'] and v['start']==t['start'] and v['fps']==30
        assert len(v['openness'])==((t['end_sample']-t['start_sample']+799)//800) and all(0<=x<=1 for x in v['openness'])
    status = ' Alternate voice preview only.' if alternate else ''
    print(f'PASS: {len(turns)} turns, {len(caps["cues"])} cues, {len(track)/RATE:.3f}s, exact WAV samples, captions and mouth envelope. Mock={m["mock"]}{status}')

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('folder'); p.add_argument('--allow-mock',action='store_true')
    p.add_argument('--allow-alternate',action='store_true',help='Validate a noncanonical voice preview')
    a=p.parse_args(); check(a.folder,a.allow_mock,allow_alternate=a.allow_alternate)
