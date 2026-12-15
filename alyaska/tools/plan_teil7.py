import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil7.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 85.3
W = [w for seg in json.load(open('plan/teil7_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("M7_01",0,None),("L7_01",at("Jäger,"[:-1]),"left"),("L7_02",at("Die",14),"in:0.5:0.4"),
     ("M7_02",at("Der",16),None),("L7_03",at("Doch",19),"soft"),("L7_04",at("Orthodoxe",23),"right"),
     ("L7_05",at("Johann"),"in:0.5:0.35"),("M7_03",(at("bei",29),False),None),("L7_06",(at("erfindet"),False),"in:0.5:0.4"),
     ("M7_04",at("In",34),None),("L7_07",at("Russland",38),"soft"),("L7_08",at("Aber",42),"left"),
     ("L7_09",(at("sondern"),False),"in:0.5:0.4"),("M7_05",at("In",47),None),("L7_10",at("Und",59),"in:0.5:0.45"),
     ("M7_06",at("Nebenan"),None),("M7_07",(at("Viele",78),False),None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    shots.append({"id":sid,"start":st,**({"move":mv} if mv else {})})
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots:
    if s["id"]=="L7_09": s["src"]="assets/teil7/L7_04.jpg"  # temp: L7_09 has modern jackets
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))

plan = {"teil":7,"audio":"assets/Teil7.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"tag","start":14.6,"end":16.7,"title":"KEINE GEWINNE MEHR","sub":""},
  {"type":"lower","start":27.1,"end":29.1,"title":"IOANN WENIAMINOW","sub":"Priester und Missionar"},
  {"type":"tag","start":42.4,"end":45.6,"title":"NICHT SOLDATEN","sub":""},
  {"type":"tag","start":45.8,"end":47.7,"title":"SONDERN PRIESTER","sub":""},
  {"type":"tag","start":59.9,"end":63.5,"title":"DER ZAR?","sub":"NIE GEHÖRT"}],
 "sfx":[{"kind":"whoosh","at":16.75,"vol":0.18},{"kind":"whoosh","at":29.1,"vol":0.16},{"kind":"whoosh","at":34.35,"vol":0.18},
        {"kind":"whoosh","at":47.7,"vol":0.18},{"kind":"whoosh","at":63.55,"vol":0.2},{"kind":"whoosh","at":78.3,"vol":0.18},
        {"kind":"riser","at":82.4,"vol":0.14},{"kind":"boom","at":84.5,"vol":0.3}],
 "ambience":[{"type":"wind","start":9.3,"end":14.5,"vol":0.06},{"type":"wind","start":20.0,"end":23.9,"vol":0.05},
             {"type":"fire","start":59.8,"end":63.6,"vol":0.05}],
 "music":{"file":"sound/bed_teil7.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil7_shots.json','w'),indent=1,ensure_ascii=False)
