import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil11.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 162.6
W = [w for seg in json.load(open('plan/teil11_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("M11_01",0,None),("R10_02",at("Viele",8),"in:0.5:0.4"),("M11_02",at("Dann",13.5),None),("M11_03",at("Der",22.5),None),
     ("L11_01",at("Die",31.5),"in:0.5:0.4"),("L11_02",at("Wer",40),"in:0.5:0.6"),("L11_03",at("Tausende",46),"soft"),
     ("M11_04",at("Ein",50.5),None),("L11_04",at("Das",56.3),"right"),("M11_05",at("Genau",60),None),
     ("M11_06",(70.32,False),None),("M11_07",at("Plötzlich",84.5),None),("L11_05",at("Ein",90.5),"in:0.5:0.4"),
     ("M11_08",at("1959",96),None),("M11_09",at("Und",100.5),None),("M11_10",at("Aus",115.5),None),
     ("M11_11",at("Im",122),None),("M11_12",at("Mitten",133.5),None),("M11_13",at("Zwischen",143),None),
     ("L11_06",at("Im",154.8),"in:0.5:0.5")]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    sh = {"id":sid,"start":st,**({"move":mv} if mv else {})}
    if sid.startswith("R10_"): sh["src"] = "assets/teil10/L10_" + sid[4:] + ".jpg"
    elif sid.endswith("b"): sh["src"] = f"assets/teil11/{sid[:-1]}.jpg"
    shots.append(sh)
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))
mt = sum(s["end"]-s["start"] for s in shots if s["id"].startswith("M")); print("map share", round(mt/END,2))

plan = {"teil":11,"audio":"assets/Teil11.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"tag","start":9.0,"end":13.6,"title":"„EISSCHRANK“","sub":"hatten die Zeitungen recht?"},
  {"type":"lower","start":32.4,"end":36.8,"title":"KANADISCHE POLIZEI","sub":"Kontrolle an der Grenze"},
  {"type":"tag","start":37.9,"end":40.2,"title":"1 TONNE GEPÄCK","sub":"Vorräte für ein ganzes Jahr"},
  {"type":"tag","start":41.0,"end":46.0,"title":"CHILKOOT-PASS","sub":"immer wieder den Berg hinauf"},
  {"type":"tag","start":46.8,"end":50.6,"title":"TAUSENDE GEBEN AUF","sub":""},
  {"type":"tag","start":56.8,"end":59.8,"title":"NOME","sub":"Gold aus dem Sand"},
  {"type":"tag","start":91.3,"end":95.3,"title":"1943 · ATTU","sub":"die Inseln werden zurückerobert"},
  {"type":"tag","start":161.0,"end":165.5,"title":"VERBOTEN","sub":"zu Fuß über das Eis"}],
 "sfx":[{"kind":"whoosh","at":8.3,"vol":0.14},{"kind":"whoosh","at":13.8,"vol":0.14},{"kind":"boom","at":14.6,"vol":0.22},
        {"kind":"riser","at":19.5,"vol":0.12},{"kind":"boom","at":21.6,"vol":0.26},{"kind":"whoosh","at":22.9,"vol":0.14},
        {"kind":"whoosh","at":31.9,"vol":0.14},{"kind":"whoosh","at":50.9,"vol":0.14},{"kind":"boom","at":53.0,"vol":0.18},
        {"kind":"whoosh","at":59.9,"vol":0.14},{"kind":"boom","at":66.6,"vol":0.2},{"kind":"boom","at":70.3,"vol":0.28},
        {"kind":"boom","at":78.2,"vol":0.24},{"kind":"whoosh","at":84.9,"vol":0.14},{"kind":"boom","at":91.0,"vol":0.2},
        {"kind":"whoosh","at":95.5,"vol":0.14},{"kind":"boom","at":98.2,"vol":0.24},{"kind":"whoosh","at":101.2,"vol":0.14},
        {"kind":"boom","at":107.3,"vol":0.2},{"kind":"whoosh","at":115.5,"vol":0.14},{"kind":"whoosh","at":122.1,"vol":0.14},
        {"kind":"riser","at":126.5,"vol":0.12},{"kind":"whoosh","at":133.7,"vol":0.14},{"kind":"whoosh","at":143.1,"vol":0.14},
        {"kind":"boom","at":151.6,"vol":0.18},{"kind":"boom","at":153.8,"vol":0.18},{"kind":"whoosh","at":155.4,"vol":0.14},
        {"kind":"boom","at":161.4,"vol":0.22}],
 "ambience":[{"type":"wind","start":32.0,"end":51.0,"vol":0.05},{"type":"wind","start":90.8,"end":95.6,"vol":0.05},
             {"type":"wind","start":155.4,"end":165.5,"vol":0.05}],
 "music":{"file":"sound/bed_teil11.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil11_shots.json','w'),indent=1,ensure_ascii=False)
