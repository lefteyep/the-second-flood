"""Prüft gesprochene Sätze mit Whisper: Soll gegen Gehörtes"""
import json,sys,os,re,difflib,numpy as np,sherpa_onnx as so
from concurrent.futures import ProcessPoolExecutor
from dsp import *
H=os.path.dirname(os.path.abspath(__file__)); A=H+'/../../game/assets/audio/voice/'; w=os.path.expanduser('~/models/sherpa-onnx-whisper-small.en/small.en-'); rec=None
def f(k):
    global rec
    if rec is None: rec=so.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',num_threads=1)
    x=resample_poly(read(A+k+'.mp3').mean(1),160,441).astype(np.float32); s=rec.create_stream(); s.accept_waveform(16000,np.concatenate([np.zeros(4000,np.float32),x/abs(x).max()*.8,np.zeros(8000,np.float32)])); rec.decode_stream(s); return k,s.result.text.strip()
if __name__=='__main__':
    d=json.load(open(H+'/quellen/stimmen.json')); ks=[k for k in d if (d[k]['text'] or re.match('HE_(Warlord|Gaoler)|attack_human_[1-7]$|attack_orc_(1|8|9|10)$|ack_orc',k)) and (not sys.argv[1:] or any(k.startswith(a) for a in sys.argv[1:]))]
    n=lambda s:re.sub(r'[^a-z ]','',(s or '').lower())
    with ProcessPoolExecutor(4) as e: R=list(e.map(f,ks,chunksize=4))
    for k,t in R:
        r=difflib.SequenceMatcher(None,n(d[k]['text']),n(t)).ratio()
        if r<.85 or not d[k]['text']: print(k,round(r,2),d[k]['text'],'|',t,d[k]['s'])
    print(len(R))
