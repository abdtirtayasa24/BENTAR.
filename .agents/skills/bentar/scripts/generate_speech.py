"""Generate immutable episode audio packages; no external deps or hidden fallback."""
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
from providers.gemini_tts import GeminiTTS, TTSError, payload
from voice_audio import RATE, decode_wav, wav_bytes, normalize, silence, envelope, mock_audio


def read_json(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def write_json(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def get_key():
    if os.environ.get('GEMINI_API_KEY'): return os.environ['GEMINI_API_KEY'].strip()
    env = WORKSPACE / '.env'
    if env.is_file():
        for line in env.read_text(encoding='utf-8-sig').splitlines():
            if line.strip().startswith('GEMINI_API_KEY='):
                return line.split('=', 1)[1].strip().strip('"\'')
    return ''


def validate(data, registry):
    def slug(v): return isinstance(v, str) and re.fullmatch(r'[a-z0-9][a-z0-9_-]{0,63}', v)
    if not isinstance(data, dict) or not slug(data.get('episode_id')) or set(data)-{'episode_id','title','turns'}:
        raise ValueError('Invalid episode object or episode_id.')
    if 'title' in data and not isinstance(data['title'], str): raise ValueError('Invalid title.')
    turns = data.get('turns')
    if not isinstance(turns, list) or not 1 <= len(turns) <= 100: raise ValueError('Need 1–100 turns.')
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
        profile = registry['characters'][t['speaker']]
        if t.get('emotion','neutral') not in profile['emotions']: raise ValueError('Unknown emotion.')
        for field, low, high in [('gap_after_ms',0,5000),('take',1,999)]:
            if field in t and (type(t[field]) is not int or not low <= t[field] <= high): raise ValueError(f'Invalid {field}.')
    if registry['model'] not in ('gemini-3.8-flash-tts','gemini-3.8-flash-lite-tts'):
        raise ValueError('Unsupported model for this API adapter; do not silently migrate.')
    if registry['provider'] != 'gemini': raise ValueError('Gemini is the only supported provider.')
    a=registry['audio']
    if (a['sample_rate'],a['channels'],a['sample_width'],a['fps']) != (24000,1,2,30): raise ValueError('Unsupported audio format or fps.')
    for name in ('default_gap_ms','intro_ms','outro_ms'):
        if type(a[name]) is not int or not 0<=a[name]<=5000: raise ValueError('Invalid audio padding.')
    if not -40 <= a['target_rms_dbfs'] <= -10 or not -12 <= a['peak_ceiling_dbfs'] <= -1 or not 0 <= a['max_gain_db'] <= 12: raise ValueError('Invalid gain staging.')


def audition(registry):
    return {'episode_id':'voice-audition','title':'BENTAR. voice audition','turns':[
        {'id':k,'speaker':k,'text':v['audition'],'emotion':'neutral','gap_after_ms':400} for k,v in registry['characters'].items()]}


def request_for(t, r):
    p = r['characters'][t['speaker']]
    style = ' '.join([r['global_style'],p['style'],p['emotions'][t.get('emotion','neutral')]])
    return payload(r['model'],p['voice'],t.get('spoken_text',t['text']),style)


def cache_key(body, t, registry):
    spec = {'api':'interactions-v1beta','body':body,'identity':registry['characters'][t['speaker']]['identity'],'take':t.get('take',1)}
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


def generate(data, registry, output, cache, client, mock=False):
    validate(data,registry)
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
            cues.extend(caption_cues(t['text'],start,end,t)); mouth.append({'turn_id':t['id'],'speaker':t['speaker'],'start':round(start/RATE,6),'fps':30,'openness':envelope(samples)})
            print(f'{t["id"]} {t["speaker"]} {len(samples)/RATE:.2f}s'+(' [TEST TONE]' if mock else ''))
        track.extend(silence(audio['outro_ms'])); dur=len(track)/RATE
        (stage/'voiceover.wav').write_bytes(wav_bytes(track))
        write_json(stage/'dialogue.json',data); write_json(stage/'voices.snapshot.json',registry)
        write_json(stage/'timeline.json',{'episode_id':data['episode_id'],'model':registry['model'],'provider':'mock-tone' if mock else 'gemini','mock':mock,'sample_rate':RATE,'fps':30,'duration_seconds':round(dur,6),'total_samples':len(track),'audio_file':'voiceover.wav','audio_sha256':hashlib.sha256((stage/'voiceover.wav').read_bytes()).hexdigest(),'caption_alignment':'estimated-within-turn; manually review','turns':turns,'cache_hits':hits,'api_requests':client.requests if client else 0})
        write_json(stage/'captions.json',{'mock':mock,'alignment':'turn boundaries measured; sub-turn estimates','cues':cues})
        write_json(stage/'mouth.json',{'mock':mock,'method':'amplitude only, not phonemes','turns':mouth})
        (stage/'captions.srt').write_text(subtitle(cues),encoding='utf-8')
        (stage/'captions.vtt').write_text(subtitle(cues,True),encoding='utf-8')
        (stage/'hyperframes-audio.html').write_text(f'<!-- Copy this inside the root composition when this folder is named audio/; choose an unused track. {"TEST TONE ONLY" if mock else ""} -->\n<audio id="bentar-vo" class="clip" src="audio/voiceover.wav" data-start="0" data-duration="{dur:.6f}" data-track-index="90"></audio>\n',encoding='utf-8')
        if output.exists(): raise ValueError('Output appeared during generation; refusing to overwrite.')
        stage.rename(output)
        print(f'Wrote {output} | {dur:.2f}s | {hits} cache hits | {client.requests if client else 0} API requests')
    finally:
        if stage.exists(): shutil.rmtree(stage)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True); group.add_argument('--dialogue',type=Path); group.add_argument('--audition',action='store_true')
    p.add_argument('--output',type=Path,required=True); p.add_argument('--registry',type=Path,default=ROOT/'voices.json'); p.add_argument('--cache',type=Path,default=WORKSPACE/'.cache/bentar/gemini'); p.add_argument('--max-requests',type=int,default=12); p.add_argument('--mock',action='store_true',help='Offline TEST TONES, not speech. Never for publishing.'); p.add_argument('--dry-run',action='store_true')
    a=p.parse_args()
    try:
        r=read_json(a.registry); d=audition(r) if a.audition else read_json(a.dialogue); validate(d,r)
        if not 0<=a.max_requests<=100: raise ValueError('Request budget must be 0–100.')
        if a.dry_run:
            missing=sum(not (a.cache/(cache_key(request_for(t,r),t,r)+'.wav')).exists() for t in d['turns'])
            print(json.dumps({'episode':d['episode_id'],'model':r['model'],'turns':len(d['turns']),'uncached_turns_upper_bound':missing,'request_budget':a.max_requests,'mock':a.mock,'requests_sent':0},indent=2)); return 0
        client=None if a.mock else GeminiTTS(get_key(),a.max_requests)
        generate(d,r,a.output,a.cache,client,a.mock); return 0
    except (TTSError,ValueError,OSError,KeyError,TypeError,wave.Error,EOFError) as exc:
        print(f'ERROR: {exc}',file=sys.stderr); return 1

if __name__=='__main__': raise SystemExit(main())
