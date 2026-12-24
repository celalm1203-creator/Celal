"""Listens to every voice/S<n>.mp3, stores word times, and compares with text/S<n>.txt. usage: voice.py"""
from zr_paths import *;import sys,re,difflib,subprocess,numpy as np
from faster_whisper import WhisperModel
L=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,'f4');N=lambda s:re.sub(r'\W','',s.lower());m=None
ids=sorted(int(f.stem[1:]) for f in (PRJ/'text').glob('S*.txt'))
for i in ids:
    f=next((str(PRJ/f'voice/S{i}.{e}') for e in('mp3','wav','m4a') if (PRJ/f'voice/S{i}.{e}').exists()),None)
    if not f: print(f'S{i}: MISSING');continue
    c=CACHE/f'words/S{i}.json';a=L(f)
    if not c.exists() or c.stat().st_mtime<os.path.getmtime(f):
        m=m or WhisperModel(str(HOME/'models/whisper'),device='cpu',compute_type='int8',cpu_threads=os.cpu_count());s,_=m.transcribe(a,language=LANG,word_timestamps=True,beam_size=3,condition_on_previous_text=False);c.write_text(json.dumps([(x.word.strip(),round(float(x.start),2),round(float(x.end),2)) for g in s for x in g.words],ensure_ascii=False))
    w=json.loads(c.read_text());t=[N(x) for x in (PRJ/f'text/S{i}.txt').read_text().split()];h=[N(x[0]) for x in w];D=[(' '.join(t[p:q]),' '.join(h[r:s]),w[min(r,len(w)-1)][1]) for o,p,q,r,s in difflib.SequenceMatcher(None,t,h,autojunk=False).get_opcodes() if o!='equal' and ''.join(t[p:q])!=''.join(h[r:s])]
    print(f'S{i}: {len(a)/16000:.1f}s, last word ends {w[-1][2]}s; written/heard differences (numbers written as digits are fine): {D}',flush=True)
