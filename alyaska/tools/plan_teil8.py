import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil8.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 151.6
W = [w for seg in json.load(open('plan/teil8_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("M8_01",0,None),("L8_01",at("Doch"),"left"),("M8_02",at("Sommer"),None),("M8_03",at("Nur"),None),
     ("L8_02",(at("Die",28),False),"in:0.5:0.45"),("L8_03",at("Die",33),"right"),("M8_04",at("Nach"),None),
     ("L8_04",at("Aber",42),"in:0.5:0.4"),("M8_05",at("wer"),None),("L8_05",at("Dass"),"soft"),
     ("L8_06",at("Die",57),"in:0.5:0.4"),("M8_06",at("In",64),None),("M8_07",at("1856"),None),
     ("L8_07",at("Der",81),"in:0.5:0.35"),("M8_08",at("Er",85),None),("L8_08",at("Da",93),"in:0.5:0.35"),
     ("L8_09",at("Wir",100),"left"),("M8_09",at("Seine"),None),("L8_10",at("Und",111),"soft"),
     ("M8_10",at("1858"),None),("M8_11",at("In",121),None),("M8_12",(at("Das",133),False),None),("M8_13",at("Aber",143),None)]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    shots.append({"id":sid,"start":st,**({"move":mv} if mv else {})})
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))

plan = {"teil":8,"audio":"assets/Teil8.mp3","insert_pauses":[],"tail":3.2,"shots":shots,
 "overlays":[
  {"type":"tag","start":13.0,"end":16.3,"title":"DIE BRITISCHE FLOTTE","sub":"überall auf der Welt"},
  {"type":"tag","start":33.5,"end":37.5,"title":"HINTERHALT","sub":""},
  {"type":"tag","start":54.4,"end":57.4,"title":"FAST ZUFALL","sub":""},
  {"type":"lower","start":58.0,"end":63.8,"title":"RAK UND HUDSON'S BAY COMPANY","sub":"Abkommen 1854"},
  {"type":"lower","start":82.0,"end":85.6,"title":"ALEXANDER II.","sub":"Zar ab 1855"},
  {"type":"lower","start":96.2,"end":99.8,"title":"GROSSFÜRST KONSTANTIN","sub":"Bruder des Zaren"},
  {"type":"tag","start":100.3,"end":102.8,"title":"ALASKA VERKAUFEN","sub":"„Wir sollten Alaska verkaufen.“"},
  {"type":"tag","start":111.8,"end":114.4,"title":"NOCH EINE ANGST","sub":""}],
 "sfx":[{"kind":"boom","at":2.35,"vol":0.22},{"kind":"whoosh","at":12.45,"vol":0.16},{"kind":"whoosh","at":16.5,"vol":0.18},
        {"kind":"boom","at":29.9,"vol":0.2},{"kind":"boom","at":31.2,"vol":0.16},{"kind":"whoosh","at":37.7,"vol":0.18},
        {"kind":"boom","at":39.7,"vol":0.24},{"kind":"whoosh","at":44.8,"vol":0.16},{"kind":"whoosh","at":64.1,"vol":0.16},
        {"kind":"boom","at":73.4,"vol":0.2},{"kind":"boom","at":78.0,"vol":0.22},{"kind":"whoosh","at":85.8,"vol":0.16},
        {"kind":"riser","at":98.4,"vol":0.14},{"kind":"boom","at":100.3,"vol":0.3},{"kind":"whoosh","at":102.9,"vol":0.16},
        {"kind":"boom","at":107.5,"vol":0.22},{"kind":"whoosh","at":114.6,"vol":0.18},{"kind":"whoosh","at":121.9,"vol":0.16},
        {"kind":"whoosh","at":133.0,"vol":0.16},{"kind":"boom","at":141.2,"vol":0.2},{"kind":"whoosh","at":143.0,"vol":0.16},
        {"kind":"riser","at":148.6,"vol":0.14},{"kind":"boom","at":150.4,"vol":0.3}],
 "ambience":[{"type":"wind","start":12.6,"end":16.5,"vol":0.06},{"type":"wind","start":53.8,"end":57.5,"vol":0.05},
             {"type":"wind","start":111.7,"end":114.6,"vol":0.06}],
 "music":{"file":"sound/bed_teil8.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil8_shots.json','w'),indent=1,ensure_ascii=False)
