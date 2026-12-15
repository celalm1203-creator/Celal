import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil10.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 157.1
W = [w for seg in json.load(open('plan/teil10_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
T1 = "assets/teil1/"
S = [("L10_01",0,"in:0.5:0.4"),("M10_01",at("7",4),None),("M10_02",at("Die",7.5),None),("L10_02",at("Auf",15.5),"in:0.5:0.4"),
     ("L10_03",at("Aber",20),"left"),("M10_04",at("Er",27.5),None),("M10_05",at("Und",31),None),("M10_06",at("Der",41.5),None),
     ("M10_07",at("Mit",46.8),None),("L10_04",at("Später",56),"in:0.5:0.4"),("L10_05",at("heimlich",62.5),"right"),
     ("M10_08",at("Und",71),None),("M10_09",at("Das",80.8),None),("M10_10",at("18",87.5),None),
     ("R1_01",at("Wieder",90.9),"in:0.5:0.45"),("R1_06",at("Die",94.7),"in:0.5:0.3"),("R1_08",at("Der",96.6),"in:0.5:0.35"),
     ("R1_10",at("Sie",98.1),"soft"),("R1_12",at("Die",100.1),"in:0.5:0.3"),("M10_11",at("Alaska",103),None),
     ("M10_12",at("Und",106.2),None),("M10_13",at("Und",114.7),None),("M10_14",at("Deshalb",119),None),
     ("L10_06",at("Nach",128.4),"in:0.5:0.4"),("L10_07",at("Häuser",133),"left"),("M10_15",at("Die",136.8),None),
     ("L10_08",at("In",148.4),"in:0.5:0.4"),("M10_16",at("In",154.5),None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    sh = {"id":sid,"start":st,**({"move":mv} if mv else {})}
    if sid.startswith("R1_"): sh["src"] = T1 + "L1_" + sid[3:] + ".jpg"
    elif sid.endswith("b"): sh["src"] = f"assets/teil10/{sid[:-1]}.jpg"
    shots.append(sh)
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))
mt = sum(s["end"]-s["start"] for s in shots if s["id"].startswith("M")); print("map share", round(mt/END,2))

plan = {"teil":10,"audio":"assets/Teil10.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"tag","start":0.4,"end":4.1,"title":"AMERIKA LACHT","sub":"die Zeitungen, März 1867"},
  {"type":"lower","start":24.0,"end":27.5,"title":"CHARLES SUMNER","sub":"Senator · Rede über 3 Stunden"},
  {"type":"tag","start":57.4,"end":62.4,"title":"GERÜCHTE","sub":"Bestechung?"},
  {"type":"tag","start":66.8,"end":70.9,"title":"NIE BEWIESEN","sub":"aber der Verdacht bleibt"},
  {"type":"tag","start":91.2,"end":94.6,"title":"WIEDER SITKA","sub":"18. Oktober 1867"},
  {"type":"tag","start":148.8,"end":154.3,"title":"WAS BLEIBT","sub":"orthodoxe Kirchen in Alaska"}],
 "sfx":[{"kind":"whoosh","at":4.3,"vol":0.16},{"kind":"boom","at":6.8,"vol":0.16},{"kind":"whoosh","at":7.6,"vol":0.14},
        {"kind":"boom","at":10.9,"vol":0.14},{"kind":"boom","at":12.5,"vol":0.14},{"kind":"boom","at":14.0,"vol":0.14},
        {"kind":"whoosh","at":28.0,"vol":0.14},{"kind":"whoosh","at":31.2,"vol":0.14},{"kind":"riser","at":35.8,"vol":0.12},
        {"kind":"boom","at":37.4,"vol":0.24},{"kind":"whoosh","at":41.7,"vol":0.14},{"kind":"boom","at":45.7,"vol":0.16},
        {"kind":"whoosh","at":46.9,"vol":0.14},{"kind":"boom","at":55.8,"vol":0.18},{"kind":"whoosh","at":71.1,"vol":0.14},
        {"kind":"boom","at":79.85,"vol":0.24},{"kind":"whoosh","at":80.9,"vol":0.14},{"kind":"whoosh","at":83.4,"vol":0.12},
        {"kind":"boom","at":87.8,"vol":0.26},{"kind":"boom","at":98.35,"vol":0.2},{"kind":"boom","at":103.2,"vol":0.26},
        {"kind":"whoosh","at":106.2,"vol":0.14},{"kind":"whoosh","at":114.7,"vol":0.14},{"kind":"whoosh","at":119.0,"vol":0.14},
        {"kind":"boom","at":126.4,"vol":0.22},{"kind":"whoosh","at":136.8,"vol":0.14},{"kind":"whoosh","at":154.5,"vol":0.14}],
 "ambience":[{"type":"wind","start":90.9,"end":102.9,"vol":0.05},{"type":"wind","start":128.5,"end":136.9,"vol":0.04},
             {"type":"wind","start":148.4,"end":157.1,"vol":0.04}],
 "music":{"file":"sound/bed_teil10.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil10_shots.json','w'),indent=1,ensure_ascii=False)
