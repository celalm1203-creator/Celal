import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil12.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
fr = 0.02; n = int(len(a)/8000/fr)
db = np.array([20*np.log10(np.sqrt((a[int(i*fr*8000):int((i+1)*fr*8000)]**2).mean())+1) for i in range(n)])
quiet = db < 32
def cut_at(t, gap=True):
    if not gap: return round(t - 0.05, 2)
    i0, i1 = int((t-0.9)/fr), int((t+0.9)/fr)
    best = None; i = i0
    while i < i1:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j-i)*fr >= 0.12:
                end = j*fr
                if best is None or abs(end - t) < abs(best - t): best = end
            i = j
        else: i += 1
    return round((best if best is not None else t) - 0.06, 2)
END = 104.55
W = [w for seg in json.load(open('plan/teil12_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("M12_01",0,None),("M12_02",6.18,None),("M12_03",14.74,None),("M12_04",22.84,None),("M12_05",30.52,None),
     ("M12_06",45.0,None),("M12_07",61.8,None),("M12_08",73.22,None),("R9_04",77.46,"in:0.5:0.35"),("R1_16",85.66,"in:0.5:0.5"),
     ("M12_09",93.1,None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else round(t - 0.06, 2)
    sh = {"id":sid,"start":st,**({"move":mv} if mv else {})}
    if sid.startswith("R9_"): sh["src"] = "assets/teil9/L9_" + sid[3:] + ".jpg"
    elif sid.startswith("R1_"): sh["src"] = "assets/teil1/L1_" + sid[3:] + ".jpg"
    shots.append(sh)
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))
mt = sum(s["end"]-s["start"] for s in shots if s["id"].startswith("M")); print("map share", round(mt/END,2))

plan = {"teil":12,"audio":"assets/Teil12.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"lower","start":77.8,"end":82.2,"title":"WILLIAM SEWARD","sub":"„Was war die wichtigste Tat Ihres Lebens?“"},
  {"type":"tag","start":83.8,"end":85.5,"title":"„DER KAUF VON ALASKA“","sub":""},
  {"type":"tag","start":90.3,"end":92.9,"title":"ER BEHIELT RECHT","sub":""}],
 "sfx":[{"kind":"boom","at":6.2,"vol":0.24},{"kind":"boom","at":10.9,"vol":0.18},{"kind":"boom","at":14.75,"vol":0.24},
        {"kind":"boom","at":21.5,"vol":0.24},{"kind":"boom","at":22.85,"vol":0.24},{"kind":"boom","at":30.53,"vol":0.24},
        {"kind":"riser","at":43.5,"vol":0.12},{"kind":"boom","at":45.05,"vol":0.26},{"kind":"whoosh","at":51.5,"vol":0.14},
        {"kind":"boom","at":58.7,"vol":0.2},{"kind":"whoosh","at":61.8,"vol":0.14},{"kind":"boom","at":65.3,"vol":0.2},
        {"kind":"whoosh","at":73.2,"vol":0.14},{"kind":"riser","at":74.6,"vol":0.12},{"kind":"boom","at":76.0,"vol":0.24},
        {"kind":"whoosh","at":77.4,"vol":0.14},{"kind":"boom","at":83.8,"vol":0.2},{"kind":"whoosh","at":85.6,"vol":0.14},
        {"kind":"whoosh","at":93.1,"vol":0.14},{"kind":"boom","at":95.8,"vol":0.16}],
 "ambience":[{"type":"wind","start":85.6,"end":93.1,"vol":0.05}],
 "music":{"file":"sound/bed_teil12.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil12_shots.json','w'),indent=1,ensure_ascii=False)
