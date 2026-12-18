"""Generate immutable voice packages with Gemini or explicitly selected OpenRouter."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import wave

ROOT = Path(__file__).resolve().parents[1]  # skill assets

def workspace_root(skill_root=ROOT):
    """Project-local installation; standalone/global copies use invocation cwd."""
    if skill_root.parent.name == "skills" and skill_root.parent.parent.name == ".agents":
        candidate = skill_root.parent.parent.parent
        if candidate != Path.home():
            return candidate
    return Path.cwd().resolve()

WORKSPACE = workspace_root()
sys.path.insert(0, str(ROOT))
from providers.gemini_tts import GeminiTTS, TTSError, TTSUnavailable, payload
from providers.openrouter_tts import (
    DELIVERY_TAGS, GEMINI_MODEL as OPENROUTER_GEMINI_MODEL, HEYGEN_MODEL, RESPONSE_FORMATS,
    VOICES as OPENROUTER_VOICES, OpenRouterTTS, gemini_payload as openrouter_gemini_payload,
    payload as openrouter_payload,
)
from voice_audio import RATE, decode_wav, wav_bytes, normalize, silence, envelope, mock_audio


def read_json(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def approved_registry(provider, model=None, episode_id=None):
    base = ROOT / 'voices.json'
    if provider == 'openrouter' and model == OPENROUTER_GEMINI_MODEL:
        if episode_id is not None and not re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', episode_id):
            raise ValueError('Invalid episode ID for OpenRouter Gemini approval.')
        folder = WORKSPACE / 'voice-references/openrouter-gemini'
        if episode_id is not None:
            folder /= episode_id
        path = folder / 'approval.json'
        if not path.is_file():
            return None
        approval = read_json(path)
        refs = approval['references']
        primary = read_json(base)
        if (approval['version'], approval['provider'], approval['model'], approval.get('episode_id'),
                approval['base_registry_sha256']) != (1, provider, model, episode_id, hashlib.sha256(base.read_bytes()).hexdigest()):
            raise ValueError('OpenRouter Gemini approval must match its scope, model and voice settings.')
        if episode_id is None and (approval.get('scope') != 'workspace' or refs.keys() != primary['characters'].keys()):
            raise ValueError('Workspace OpenRouter Gemini approval must cover the full cast.')
        if not refs or not refs.keys() <= primary['characters'].keys():
            raise ValueError('OpenRouter Gemini approval must name the approved speakers.')
        for speaker, sha in refs.items():
            reference = folder / f'{speaker}-reference.wav'
            if not reference.is_file() or hashlib.sha256(reference.read_bytes()).hexdigest() != sha:
                raise ValueError(f'OpenRouter Gemini approval reference does not match for {speaker}.')
        return dict(primary, provider=provider, model=model, status='approved', approval=approval,
                    characters={speaker: primary['characters'][speaker] for speaker in refs})
    return read_json(base if provider == 'gemini' else WORKSPACE / 'voice-references/openrouter/voices.approved.json')


def approval_episode(registry, episode_id):
    # Resolve old takes against their original episode record, not a later workspace approval.
    return None if registry.get('approval', {}).get('scope') == 'workspace' else episode_id


def reference_path(provider, speaker, model=None, episode_id=None):
    folder = provider
    if provider == 'openrouter' and model == OPENROUTER_GEMINI_MODEL:
        folder = 'openrouter-gemini' if episode_id is None else f'openrouter-gemini/{episode_id}'
    return f'voice-references/{folder}/{speaker}-reference.wav'


def write_json(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def get_setting(name):
    if os.environ.get(name): return os.environ[name].strip()
    env = WORKSPACE / '.env'
    if env.is_file():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            key, sep, value = line.partition('=')
            if sep and key.strip() == name:
                return value.strip().strip('"\'')
    return ''


def get_key(name='GEMINI_API_KEY'):
    return get_setting(name)


def validate(data, registry):
    def slug(v): return isinstance(v, str) and re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', v)
    if not isinstance(data, dict) or not slug(data.get('episode_id')) or set(data)-{'episode_id','title','turns'}:
        raise ValueError('Invalid episode object or episode_id.')
    if 'title' in data and not isinstance(data['title'], str): raise ValueError('Invalid title.')
    turns = data.get('turns')
    if not isinstance(turns, list) or not 1 <= len(turns) <= 100: raise ValueError('Need 1–100 turns.')
    provider, model = registry['provider'], registry['model']
    seen = set()
    for t in turns:
        if not isinstance(t, dict) or set(t)-{'id','speaker','text','spoken_text','emotion','gap_after_ms','take'} or not slug(t.get('id')) or t['id'] in seen:
            raise ValueError('Invalid or duplicate turn ID / field.')
        seen.add(t['id'])
        if t.get('speaker') not in registry['characters']: raise ValueError('Unknown speaker.')
        for field in ('text', 'spoken_text'):
            if field == 'spoken_text' and field not in t: continue
            value = t.get(field)
            if not isinstance(value, str) or not value.strip() or len(value)>600 or '\n' in value or '\r' in value or '<' in value or '>' in value:
                raise ValueError(f'{t["id"]}: {field} must be plain single-line transcript (1–600 chars, no tags).')
        if provider == 'openrouter' and any(c in t.get('spoken_text', t['text']) for c in '[]'):
            raise ValueError(f'{t["id"]}: Keep bracketed audio tags out of the transcript; the adapter applies them.')
        profile = registry['characters'][t['speaker']]
        if t.get('emotion','neutral') not in profile['emotions']: raise ValueError('Unknown emotion.')
        for field, low, high in [('gap_after_ms',0,5000),('take',1,999)]:
            if field in t and (type(t[field]) is not int or not low <= t[field] <= high): raise ValueError(f'Invalid {field}.')
    if not ((provider == 'gemini' and model in ('gemini-3.8-flash-tts', 'gemini-3.8-flash-lite-tts'))
            or (provider == 'openrouter' and model in RESPONSE_FORMATS
                and registry['status'] in ('alternate', 'approved'))):
        raise ValueError('Unsupported speech provider or model.')
    a=registry['audio']
    if (a['sample_rate'],a['channels'],a['sample_width'],a['fps']) != (24000,1,2,30): raise ValueError('Unsupported audio format or fps.')
    for name in ('default_gap_ms','intro_ms','outro_ms'):
        if type(a[name]) is not int or not 0<=a[name]<=5000: raise ValueError('Invalid audio padding.')
    if not -40 <= a['target_rms_dbfs'] <= -10 or not -12 <= a['peak_ceiling_dbfs'] <= -1 or not 0 <= a['max_gain_db'] <= 12: raise ValueError('Invalid gain staging.')


def audition(registry):
    return {'episode_id':'voice-audition','title':'BENTAR. voice audition','turns':[
        {'id':k,'speaker':k,'text':v['audition'],'emotion':'neutral','gap_after_ms':400} for k,v in registry['characters'].items()]}


def alternate_registry(dialogue, primary, voices):
    speakers = {turn['speaker'] for turn in dialogue['turns']}
    if not isinstance(voices, dict) or not speakers <= voices.keys() <= primary['characters'].keys():
        raise ValueError('Provide an OpenRouter voice for every speaking character, with no unknown speakers.')
    if any(not isinstance(v, str) or v not in OPENROUTER_VOICES for v in voices.values()):
        raise ValueError('Use stock voice IDs supported by the OpenRouter free HeyGen model.')
    if len({voices[speaker] for speaker in speakers}) != len(speakers):
        raise ValueError('Choose distinct OpenRouter voices for the speaking characters.')
    profiles = {speaker: dict(primary['characters'][speaker], voice=voice,
                             identity=f'{speaker.upper()}/preview-heygen-{voice}',
                             delivery_tags=DELIVERY_TAGS.get(speaker, {}).copy())
                for speaker, voice in voices.items()}
    return dict(primary, provider='openrouter', model=HEYGEN_MODEL, status='alternate',
                characters=profiles)


def openrouter_registry(dialogue, primary, voice_map):
    model = get_setting('OPENROUTER_TTS_MODEL') or HEYGEN_MODEL
    if model not in RESPONSE_FORMATS:
        raise ValueError(f'OPENROUTER_TTS_MODEL must be {HEYGEN_MODEL} or {OPENROUTER_GEMINI_MODEL}.')
    if model == OPENROUTER_GEMINI_MODEL:
        if voice_map is not None:
            raise ValueError('OpenRouter voice maps are only supported with the free HeyGen model.')
        if primary == approved_registry('gemini'):
            speakers = {turn['speaker'] for turn in dialogue['turns']}
            for scope in (dialogue['episode_id'], None):
                approved = approved_registry('openrouter', model, scope)
                if approved and speakers <= approved['characters'].keys():
                    return approved
        return dict(primary, provider='openrouter', model=model, status='alternate')
    if voice_map is not None:
        return alternate_registry(dialogue, primary, read_json(voice_map))
    return approved_registry('openrouter')


def request_for(t, r):
    p = r['characters'][t['speaker']]
    transcript = t.get('spoken_text', t['text'])
    emotion = t.get('emotion', 'neutral')
    if r['provider'] == 'openrouter' and r['model'] == HEYGEN_MODEL:
        return openrouter_payload(p['voice'], transcript, p['delivery_tags'].get(emotion))
    style = ' '.join([r['global_style'],p['style'],p['emotions'][emotion]])
    if r['provider'] == 'openrouter':
        return openrouter_gemini_payload(p['voice'], transcript, style)
    return payload(r['model'],p['voice'],transcript,style)


def cache_key(body, t, registry):
    api = 'interactions-v1beta' if registry['provider'] == 'gemini' else 'openrouter-speech-v1'
    spec = {'api':api,'body':body,'identity':registry['characters'][t['speaker']]['identity'],'take':t.get('take',1)}
    return hashlib.sha256(json.dumps(spec,ensure_ascii=False,sort_keys=True).encode()).hexdigest()


def atomic_write(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        f.write(data); tmp=Path(f.name)
    try: os.replace(tmp,path)
    finally: tmp.unlink(missing_ok=True)


def chunks(text):
    words=text.split(); result=[]
    while words:
        n=min(7,len(words))
        if len(words)==8 or len(words)==9: n=len(words)//2
        if len(words)>7:
            for i in range(min(n, len(words)-3),2,-1):
                if words[i-1].endswith(('.',',','?','!',';',':')): n=i; break
        result.append(' '.join(words[:n])); words=words[n:]
    return result


def caption_cues(text,start,end,turn):
    lines=chunks(text); weights=[max(1,len(x.replace(' ',''))) for x in lines]; total=sum(weights)
    out=[]; cum=0
    for line,w in zip(lines,weights):
        a=start+round((end-start)*cum/total); cum+=w; b=start+round((end-start)*cum/total)
        if b<=a: raise ValueError('Audio too short for captions.')
        out.append({'turn_id':turn['id'],'speaker':turn['speaker'],'start':round(a/RATE,6),'end':round(b/RATE,6),'text':line,'timing':'turn-boundary' if len(lines)==1 else 'estimated-within-turn'})
    return out


def stamp(seconds,sep):
    ms=round(seconds*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02}{sep}{ms:03}'


def subtitle(cues,vtt=False):
    sep='.' if vtt else ','
    return ('WEBVTT\n\n' if vtt else '')+'\n'.join(f'{i+1}\n{stamp(c["start"],sep)} --> {stamp(c["end"],sep)}\n{c["text"]}\n' for i,c in enumerate(cues))


def generate(data, registry, output, cache, client, mock=False, *, prior_requests=0):
    validate(data,registry)
    provider = registry['provider']
    scope = approval_episode(registry, data['episode_id'])
    approved = (not mock and registry.get('status') == 'approved'
                and registry == approved_registry(provider, registry['model'], scope))
    if provider == 'openrouter' and registry['status'] == 'approved' and not approved:
        raise ValueError('OpenRouter approval requires the workspace approved registry.')
    output=Path(output).resolve(); cache=Path(cache)
    if output.exists(): raise ValueError('Output already exists. Choose a new directory to preserve previous takes.')
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='.bentar-audio-',dir=output.parent))
    audio=registry['audio']; track=silence(audio['intro_ms']); turns=[]; cues=[]; mouth=[]; hits=0
    try:
        (stage/'turns').mkdir()
        for idx,t in enumerate(data['turns']):
            body=request_for(t,registry); key=cache_key(body,t,registry); cached=cache/(key+'.wav')
            if mock: raw=mock_audio(t.get('spoken_text',t['text']))
            elif cached.exists(): raw=cached.read_bytes(); hits+=1
            else:
                raw=client.generate(body)
                normalize(decode_wav(raw),audio)  # validate nonempty, non-silent before caching
                atomic_write(cached,raw)
            samples=normalize(decode_wav(raw),audio)
            name=f'{idx+1:03d}-{t["id"]}-{t["speaker"]}.wav'; relative='turns/'+name
            (stage/relative).write_bytes(wav_bytes(samples))
            start=len(track); track.extend(samples); end=len(track)
            gap=t.get('gap_after_ms', audio['default_gap_ms']) if idx<len(data['turns'])-1 else t.get('gap_after_ms',0)
            track.extend(silence(gap)); p=registry['characters'][t['speaker']]
            turns.append({'id':t['id'],'speaker':t['speaker'],'voice':p['voice'],'identity':p['identity'],'emotion':t.get('emotion','neutral'),'take':t.get('take',1),'text':t['text'],'spoken_text':t.get('spoken_text',t['text']),'start_sample':start,'end_sample':end,'start':round(start/RATE,6),'end':round(end/RATE,6),'duration':round((end-start)/RATE,6),'gap_after_ms':gap,'file':relative,'cache_key':key,'sha256':hashlib.sha256((stage/relative).read_bytes()).hexdigest()})
            if approved:
                turns[-1]['voice_reference'] = reference_path(provider, t['speaker'], registry['model'], scope)
            cues.extend(caption_cues(t['text'],start,end,t)); mouth.append({'turn_id':t['id'],'speaker':t['speaker'],'start':round(start/RATE,6),'fps':30,'openness':envelope(samples)})
            print(f'{t["id"]} {t["speaker"]} {len(samples)/RATE:.2f}s'+(' [TEST TONE]' if mock else ''))
        track.extend(silence(audio['outro_ms'])); dur=len(track)/RATE
        (stage/'voiceover.wav').write_bytes(wav_bytes(track))
        write_json(stage/'dialogue.json',data); write_json(stage/'voices.snapshot.json',registry)
        requests = prior_requests + (client.requests if client else 0)
        provider = 'mock-tone' if mock else provider
        provenance = {'voice_status': 'approved'} if approved else {}
        if provider == 'openrouter':
            provenance.update(voice_status=registry['status'], primary_api_requests=prior_requests)
        write_json(stage/'timeline.json',{'episode_id':data['episode_id'],'model':registry['model'],'provider':provider,'mock':mock,'sample_rate':RATE,'fps':30,'duration_seconds':round(dur,6),'total_samples':len(track),'audio_file':'voiceover.wav','audio_sha256':hashlib.sha256((stage/'voiceover.wav').read_bytes()).hexdigest(),'caption_alignment':'estimated-within-turn; manually review','turns':turns,'cache_hits':hits,'api_requests':requests,**provenance})
        write_json(stage/'captions.json',{'mock':mock,'alignment':'turn boundaries measured; sub-turn estimates','cues':cues})
        write_json(stage/'mouth.json',{'mock':mock,'method':'amplitude only, not phonemes','turns':mouth})
        (stage/'captions.srt').write_text(subtitle(cues),encoding='utf-8')
        (stage/'captions.vtt').write_text(subtitle(cues,True),encoding='utf-8')
        (stage/'hyperframes-audio.html').write_text(f'<!-- Copy this inside the root composition when this folder is named audio/; choose an unused track. {"TEST TONE ONLY" if mock else ""} -->\n<audio id="bentar-vo" class="clip" src="audio/voiceover.wav" data-start="0" data-duration="{dur:.6f}" data-track-index="90"></audio>\n',encoding='utf-8')
        if output.exists(): raise ValueError('Output appeared during generation; refusing to overwrite.')
        stage.rename(output)
        print(f'Wrote {output} | {provider} | {dur:.2f}s | {hits} cache hits | {requests} API requests')
    finally:
        if stage.exists(): shutil.rmtree(stage)


def uncached_turns(data, registry, cache):
    keys = {cache_key(request_for(turn, registry), turn, registry) for turn in data['turns']}
    return sum(not (cache / (key + '.wav')).is_file() for key in keys)


def generate_with_fallback(data, registry, output, cache, primary, alternate, alternate_cache, key, budget):
    try:
        generate(data, registry, output, cache, primary)
    except TTSUnavailable as exc:
        remaining = budget - primary.requests
        if uncached_turns(data, alternate, alternate_cache) > remaining:
            raise TTSError(f'{exc} Remaining request budget cannot cover an entire OpenRouter take.') from None
        print(f'{exc} Starting the OpenRouter {alternate["status"]} take from turn one.', file=sys.stderr)
        generate(data, alternate, output, alternate_cache, OpenRouterTTS(key, remaining),
                 prior_requests=primary.requests)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True); group.add_argument('--dialogue',type=Path); group.add_argument('--audition',action='store_true')
    modes=p.add_mutually_exclusive_group()
    modes.add_argument('--openrouter', action='store_true', help='Generate with the model set in OPENROUTER_TTS_MODEL')
    modes.add_argument('--openrouter-preview', type=Path, metavar='VOICE_MAP', help='Generate a HeyGen alternate take with a custom voice map')
    modes.add_argument('--openrouter-fallback', nargs='?', const=True, type=Path, metavar='VOICE_MAP',
                       help='Try Gemini first; restart with the configured OpenRouter model, optionally with a HeyGen voice map')
    modes.add_argument('--mock',action='store_true',help='Offline TEST TONES, not speech. Never for publishing.')
    p.add_argument('--output',type=Path,required=True); p.add_argument('--registry',type=Path,default=ROOT/'voices.json'); p.add_argument('--cache',type=Path); p.add_argument('--max-requests',type=int,default=12); p.add_argument('--dry-run',action='store_true')
    a=p.parse_args()
    try:
        r=read_json(a.registry)
        if r['provider'] != 'gemini': raise ValueError('The primary registry must use Gemini.')
        d=audition(r) if a.audition else read_json(a.dialogue); validate(d,r)
        if not 0<=a.max_requests<=100: raise ValueError('Request budget must be 0–100.')
        cache = a.cache or WORKSPACE/'.cache/bentar/gemini'
        alt_cache = a.cache/'openrouter' if a.cache else WORKSPACE/'.cache/bentar/openrouter'
        direct_openrouter = a.openrouter or a.openrouter_preview is not None
        alternate = None
        if direct_openrouter or a.openrouter_fallback:
            voice_map = a.openrouter_preview or (None if a.openrouter_fallback is True else a.openrouter_fallback)
            alternate = openrouter_registry(d, r, voice_map)
            validate(d, alternate)
        if direct_openrouter:
            r, cache = alternate, alt_cache
        if a.dry_run:
            report = {'episode':d['episode_id'],'provider':r['provider'],'model':r['model'],'turns':len(d['turns']),
                      'uncached_turns_upper_bound':uncached_turns(d,r,cache),'request_budget':a.max_requests,'mock':a.mock,'requests_sent':0}
            if direct_openrouter:
                report['voice_status'] = r['status']
            if a.openrouter_fallback:
                report['fallback'] = {'provider':alternate['provider'], 'model':alternate['model'],
                                      'uncached_turns_upper_bound':uncached_turns(d,alternate,alt_cache), 'voice_status':alternate['status']}
            print(json.dumps(report,indent=2)); return 0
        if direct_openrouter:
            generate(d,r,a.output,cache,OpenRouterTTS(get_key('OPENROUTER_API_KEY'),a.max_requests))
        else:
            client=None if a.mock else GeminiTTS(get_key(),a.max_requests)
            if a.openrouter_fallback:
                generate_with_fallback(d,r,a.output,cache,client,alternate,alt_cache,get_key('OPENROUTER_API_KEY'),a.max_requests)
            else:
                generate(d,r,a.output,cache,client,a.mock)
        return 0
    except (TTSError,ValueError,OSError,KeyError,TypeError,wave.Error,EOFError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
