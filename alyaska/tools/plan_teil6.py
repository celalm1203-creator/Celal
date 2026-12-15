import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil6.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 165.45
W = [w for seg in json.load(open('plan/teil6_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("L6_01",0,"in"),("M6_01",at("Mehl"),None),("M6_02",at("Manchmal"),None),
     ("L6_02",at("In",19),"in:0.5:0.4"),("L6_03",at("Menschen",22),"in:0.5:0.45"),
     ("M6_03",at("1806"),None),("L6_04",at("Nikolai"),"in:0.5:0.35"),("L6_05",at("Was",32),"left"),
     ("M6_04",at("Rezanov",34),None),("L6_06",at("In",45),"right"),("L6_07",at("Sie",49.9),"in:0.5:0.35"),
     ("L6_04b",at("Rezanov",53),"in:0.5:0.3"),("L6_08",at("Historiker"),"left"),("L6_09",(at("Liebe"),False),"in:0.5:0.4"),
     ("L6_10",(at("kühle"),False),"right"),("L6_11",at("Das",62),"in:0.5:0.4"),("M6_05",at("Die",66),None),
     ("L6_12",at("Rezanov",70),"soft"),("M6_06",at("Er",73),None),
     ("L6_13",at("Koncepcion",85),"in:0.5:0.4"),("L6_14",at("Sie",90),"in:0.5:0.35"),("L6_15",at("In",93),"soft"),
     ("M6_07",at("Doch",98),None),("M6_08",at("1812"),None),("L6_16",at("Fort",110),"in:0.5:0.45"),
     ("L6_17",at("Aber",114),"left"),("L6_18",at("Und",118),"right"),("M6_09",at("1841"),None),
     ("M6_10",at("Der",125),None),("L6_19",at("Johann"),"in:0.5:0.35"),("M6_11",(at("in",130),False),None),
     ("L6_20",at("Und",138),"soft"),("M6_12",at("Nur",140),None),("L6_21",at("etwas",147),"in:0.5:0.5"),
     ("L6_22",at("Gold",149),"in"),("M6_13",at("Der",150),None),("M6_14",at("Die",156),None),
     ("M6_15",at("Und",161),None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    sh = {"id":sid,"start":st,**({"move":mv} if mv else {})}
    if sid == "L6_04b": sh["src"] = "assets/teil6/L6_04.jpg"
    shots.append(sh)
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))

plan = {"teil":6,"audio":"assets/Teil6.mp3","insert_pauses":[],"tail":2.8,"shots":shots,
 "overlays":[
  {"type":"tag","start":22.9,"end":25.6,"title":"SKORBUT","sub":"KRANKHEIT DES HUNGERS"},
  {"type":"lower","start":30.9,"end":33.9,"title":"NIKOLAI RESANOW","sub":"Kammerherr des Zaren"},
  {"type":"lower","start":50.4,"end":52.4,"title":"CONCEPCIÓN ARGÜELLO","sub":"Tochter des Kommandanten"},
  {"type":"tag","start":52.55,"end":53.7,"title":"15","sub":"JAHRE","count":{"to":15,"fmt":"{}","dur":0.6,"dec":0}},
  {"type":"tag","start":54.55,"end":56.3,"title":"42","sub":"JAHRE","count":{"to":42,"fmt":"{}","dur":0.7,"dec":0}},
  {"type":"tag","start":59.4,"end":60.55,"title":"LIEBE?","sub":""},
  {"type":"tag","start":60.65,"end":62.1,"title":"BERECHNUNG?","sub":""},
  {"type":"tag","start":95.0,"end":98.4,"title":"JUNO UND AWOS","sub":"ROCKOPER · 1981"},
  {"type":"lower","start":110.8,"end":114.5,"title":"FORT ROSS","sub":"Russische Festung in Kalifornien"},
  {"type":"lower","start":128.2,"end":130.2,"title":"JOHANN AUGUST SUTTER","sub":"Auswanderer aus Baden"},
  {"type":"tag","start":149.4,"end":150.3,"title":"GOLD!","sub":""}],
 "sfx":[{"kind":"whoosh","at":2.45,"vol":0.18},{"kind":"whoosh","at":25.8,"vol":0.2},{"kind":"whoosh","at":34.6,"vol":0.18},
        {"kind":"boom","at":42.3,"vol":0.22},{"kind":"whoosh","at":73.45,"vol":0.18},{"kind":"boom","at":83.95,"vol":0.3},
        {"kind":"whoosh","at":98.4,"vol":0.18},{"kind":"boom","at":123.2,"vol":0.22},{"kind":"riser","at":138.0,"vol":0.14},
        {"kind":"boom","at":141.8,"vol":0.25},{"kind":"boom","at":149.3,"vol":0.32},{"kind":"whoosh","at":150.25,"vol":0.2},
        {"kind":"riser","at":161.2,"vol":0.13},{"kind":"boom","at":164.9,"vol":0.25}],
 "ambience":[{"type":"wind","start":19.6,"end":25.9,"vol":0.07},{"type":"wind","start":80.4,"end":85.2,"vol":0.06},
             {"type":"wind","start":114.6,"end":122.6,"vol":0.05}],
 "music":{"file":"sound/bed_teil6.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil6_shots.json','w'),indent=1,ensure_ascii=False)
