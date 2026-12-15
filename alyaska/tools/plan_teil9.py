import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil9.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 149.3
W = [w for seg in json.load(open('plan/teil9_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("M9_01",0,None),("M9_02",at("In",7),None),("M9_03",at("1863"),None),("L9_01",at("Sie",19),"in:0.5:0.4"),
     ("M9_04",at("Der",23),None),("L9_02",(at("In",27),False),"in:0.5:0.45"),("L9_03",at("und",36),"in:0.5:0.35"),
     ("M9_06",at("Die",41),None),("M9_07",at("Stöckel",49),None),("L9_04",at("Seward",56),"in:0.5:0.35"),
     ("L9_05",at("Im",59),"left"),("L9_06",at("dringt"),"in:0.5:0.4"),("L9_07",at("Ein",69),"right"),("L9_08",at("Der",74),"in:0.5:0.4"),
     ("L9_09",at("Seward",78),"soft"),("L9_04b",at("Aber",87),"in:0.6:0.3"),("M9_09",at("Und",89),None),
     ("L9_10",at("Die",98),"in:0.5:0.4"),("M9_10",at("Seward",100),None),("L9_11",at("29",109),"soft"),
     ("L9_12",at("Da",117),"left"),("L9_11b",at("Seward",123),"in:0.4:0.55"),("L9_13",at("Mitten"),"soft"),
     ("L9_14",at("Beamte"),"in:0.5:0.4"),("L9_15",at("30",139),"in:0.5:0.4"),("M9_12",at("In",145),None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    sh = {"id":sid,"start":st,**({"move":mv} if mv else {})}
    if sid.endswith("b"): sh["src"] = f"assets/teil9/{sid[:-1]}.jpg"
    shots.append(sh)
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))

plan = {"teil":9,"audio":"assets/Teil9.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"tag","start":19.7,"end":23.3,"title":"GESTE DER FREUNDSCHAFT","sub":"gegen Großbritannien"},
  {"type":"tag","start":28.6,"end":35.6,"title":"GEHEIME RUNDE","sub":"Zar · Konstantin · Gortschakow · Reutern"},
  {"type":"lower","start":37.0,"end":41.0,"title":"EDUARD VON STÖCKEL","sub":"russischer Gesandter in Washington"},
  {"type":"lower","start":56.5,"end":59.2,"title":"WILLIAM SEWARD","sub":"US-Außenminister"},
  {"type":"tag","start":59.5,"end":64.5,"title":"14. APRIL 1865","sub":"die Nacht des Lincoln-Attentats"},
  {"type":"tag","start":85.4,"end":87.0,"title":"ER ÜBERLEBT","sub":""},
  {"type":"tag","start":110.4,"end":116.9,"title":"29. MÄRZ 1867","sub":"abends"},
  {"type":"tag","start":126.5,"end":130.4,"title":"WARUM WARTEN?","sub":"„Warum bis morgen warten? Heute Nacht!“"},
  {"type":"tag","start":140.1,"end":144.9,"title":"30. MÄRZ 1867","sub":"4 Uhr morgens – unterschrieben"}],
 "sfx":[{"kind":"boom","at":1.9,"vol":0.22},{"kind":"whoosh","at":7.0,"vol":0.16},{"kind":"whoosh","at":12.3,"vol":0.16},
        {"kind":"whoosh","at":23.4,"vol":0.16},{"kind":"riser","at":40.0,"vol":0.14},{"kind":"boom","at":43.0,"vol":0.3},
        {"kind":"whoosh","at":49.1,"vol":0.16},{"kind":"boom","at":59.4,"vol":0.2},{"kind":"boom","at":75.7,"vol":0.24},
        {"kind":"whoosh","at":89.7,"vol":0.16},{"kind":"whoosh","at":101.0,"vol":0.16},{"kind":"boom","at":107.5,"vol":0.26},
        {"kind":"whoosh","at":110.1,"vol":0.16},{"kind":"boom","at":119.6,"vol":0.18},{"kind":"riser","at":141.8,"vol":0.14},
        {"kind":"boom","at":143.8,"vol":0.3},{"kind":"whoosh","at":145.0,"vol":0.16}],
 "ambience":[{"type":"fire","start":27.9,"end":41.2,"vol":0.04},{"type":"fire","start":110.1,"end":130.9,"vol":0.04},
             {"type":"wind","start":59.2,"end":69.9,"vol":0.05}],
 "music":{"file":"sound/bed_teil9.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil9_shots.json','w'),indent=1,ensure_ascii=False)
