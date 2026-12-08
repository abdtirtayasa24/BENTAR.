import base64
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
from generate_speech import generate, validate, read_json, request_for, cache_key, audition
from providers.gemini_tts import GeminiTTS, TTSError, extract_audio
from voice_audio import mock_audio
from check_voice import check

class VoiceTests(unittest.TestCase):
    def setUp(self):
        self.r=read_json(ROOT/'voices.json'); self.d=read_json(ROOT/'examples/dialogue.json')
    def test_contract(self):
        validate(self.d,self.r)
        p=request_for(self.d['turns'][0],self.r)
        self.assertEqual(p['model'],'gemini-3.8-flash-tts')
        self.assertEqual(p['generation_config']['speech_config'],[{'voice':'Fenrir'}])
        self.assertEqual(p['input'][0]['content'][0]['text'],self.d['turns'][0]['text'])
        self.assertIn('skeptical',p['input'][0]['content'][0]['annotations'][0]['style'])
    def test_invalid(self):
        for field,value in [('speaker','unknown'),('id','../evil'),('gap_after_ms',-1),('emotion','unknown'),('text','<laugh>'),('take',True)]:
            d=copy.deepcopy(self.d); d['turns'][0][field]=value
            with self.assertRaises(ValueError): validate(d,self.r)
        d=copy.deepcopy(self.d); d['turns'][1]['id']=d['turns'][0]['id']
        with self.assertRaises(ValueError): validate(d,self.r)
    def test_cache_key_changes(self):
        t=self.d['turns'][0]; p=request_for(t,self.r); k=cache_key(p,t,self.r)
        t['take']=2; self.assertNotEqual(k,cache_key(p,t,self.r))
    def test_response(self):
        raw=mock_audio('test tone')
        response={'steps':[{'type':'model_output','content':[{'type':'audio','data':base64.b64encode(raw).decode()}]}]}
        self.assertEqual(extract_audio(response),raw)
        with self.assertRaises(TTSError): extract_audio({'steps':[]})
    def test_mock_and_real_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); generate(audition(self.r),self.r,p/'out',p/'cache',None,True)
            check(p/'out',True)
            with self.assertRaises(AssertionError): check(p/'out')
            self.assertFalse((p/'cache').exists())
            with self.assertRaises(ValueError): generate(self.d,self.r,p/'out',p/'cache',None,True)
    def test_cache_with_stub(self):
        class Stub:
            requests=0
            def generate(self,body):
                self.requests+=1; return mock_audio(body['input'][0]['content'][0]['text'])
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); c=Stub(); d=audition(self.r)
            generate(d,self.r,p/'one',p/'cache',c); self.assertEqual(c.requests,4)
            c=Stub(); generate(d,self.r,p/'two',p/'cache',c); self.assertEqual(c.requests,0)
            check(p/'two'); self.assertEqual((p/'one/voiceover.wav').read_bytes(),(p/'two/voiceover.wav').read_bytes())
    def test_budget_and_rate_limit(self):
        c=GeminiTTS('dummy',0)
        with self.assertRaises(TTSError): c.generate({})
        self.assertEqual(c.requests,0)
        c=GeminiTTS('dummy',12)
        with patch('urllib.request.urlopen',side_effect=urllib.error.HTTPError('https://example.org',429,'quota',None,None)):
            with self.assertRaises(TTSError): c.generate({})
        self.assertEqual(c.requests,1)
    def test_failure_does_not_publish(self):
        class Stub:
            requests=0
            def generate(self,body):
                self.requests+=1
                if self.requests>1: raise TTSError('mock failure')
                return mock_audio('test')
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            with self.assertRaises(TTSError): generate(audition(self.r),self.r,p/'out',p/'cache',Stub())
            self.assertFalse((p/'out').exists()); self.assertEqual(len(list((p/'cache').glob('*.wav'))),1)

if __name__=='__main__': unittest.main()
