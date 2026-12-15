import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil5.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 169.09
W = [w for seg in json.load(open('plan/teil5_whisper.json')) for w in seg['words']]
def at(word, after=0.0, prefix=False):
    for s,e,t in W:
        tok = t.strip().strip('.,:;!?').lower()
        if s >= after and (tok.startswith(word.lower()) if prefix else tok == word.lower()): return s
    raise SystemExit("not found: %s after %s" % (word, after))
S = [("L5_01",0,"in"),("L5_02",at("Chinesische"),"left"),("L5_03",at("Von",9),"in:0.5:0.4"),
     ("L5_04",at("Man",12),"in"),("L5_05",at("Hunderte"),"right"),("L5_06",at("In",19),"in:0.5:0.5"),
     ("L5_07",at("Planken"),"left"),("M5_01",at("Von",24),None),
     ("L5_08",at("Auf",28),"right"),("L5_09",at("Sie",31),"in:0.5:0.4"),("L5_10",at("In",34),"left"),
     ("L5_11",at("jagen",36),"in"),("L5_12",at("Die",40),"soft"),("L5_13",at("Also"),"right"),
     ("L5_14",at("Sie",45),"in:0.5:0.4"),("L5_15",at("Die",47.5),"left"),("L5_16",at("Wer"),"soft"),
     ("L5_17",at("Dazu",53),"right"),("L5_18",at("In",56),"softout"),
     ("M5_02",(61.62,False),None),("L5_19",(at("Grigori"),False),"in:0.5:0.4"),("L5_20",at("Insel",66),"left"),
     ("L5_21",at("1799"),"in:0.5:0.4"),("L5_22",at("Russisch",72,True),"right"),("L5_23",at("Sie",78),"soft"),
     ("L5_24",at("Eine",81),"in"),("L5_25",at("Schiffen",81),"left"),("L5_26",at("Eigentlich"),"soft"),
     ("L5_27",at("Ihr",89),"in:0.5:0.4"),("L5_28",at("Als",95),"right"),("L5_29",at("Sein",98),"in"),
     ("L5_30",at("verbringt",98),"left"),("L5_31",at("Baranov",104),"in:0.5:0.5"),("L5_32",at("Denn",108),"right"),
     ("L5_33",at("28",113),"soft"),("L5_34",at("fast",113),"in"),
     ("M5_03",at("Süden",119.9),None),("L5_35",at("Aber",124),"in:0.5:0.4"),("L5_36",at("Sie",127),"left"),
     ("L5_37",at("1802"),"in"),("L5_38",at("Kaum"),"softout"),("L5_39",at("Zwei",136),"right"),
     ("L5_40",at("Nach",140),"in"),("L5_41",at("Nov",144,True),"in:0.5:0.45"),("L5_42",at("Die",147.8),"soft"),
     ("L5_43",at("Flagge",148),"in:0.5:0.3"),("L5_44",at("Sitka",152),"right"),("L5_45",at("Bibliothek",True and 154),"in"),
     ("L5_46",at("Werft",154),"left"),("L5_47",at("Seeleute",158),"in:0.5:0.4"),("L5_48",at("Aber",163),"soft"),
     ("L5_49",at("Es",167),"in:0.5:0.4")]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    shots.append({"id":sid,"start":st,**({"move":mv} if mv else {})})
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))

plan = {"teil":5,"audio":"assets/Teil5.mp3","insert_pauses":[],"tail":2.6,"shots":shots,
 "overlays":[
  {"type":"tag","start":13.3,"end":15.8,"title":"WEICHES GOLD","sub":"SEEOTTERFELL"},
  {"type":"lower","start":16.3,"end":19.0,"title":"PROMYSCHLENNIKI","sub":"Pelzjäger aus Sibirien"},
  {"type":"lower","start":29.5,"end":31.8,"title":"ALEUTEN","sub":"Das Volk der Inseln"},
  {"type":"lower","start":65.0,"end":67.6,"title":"GRIGORI SCHELICHOW","sub":"Pelzhändler"},
  {"type":"lower","start":72.0,"end":74.6,"title":"ZAR PAUL I.","sub":"Kaiser von Russland"},
  {"type":"tag","start":75.2,"end":78.6,"title":"1799","sub":"RUSSISCH-AMERIKANISCHE KOMPANIE"},
  {"type":"lower","start":90.6,"end":94.9,"title":"ALEXANDER BARANOW","sub":"Chef der Kompanie in Alaska"},
  {"type":"tag","start":96.4,"end":98.7,"title":"43 JAHRE","sub":"ALT","count":{"to":43,"fmt":"{} JAHRE","dur":0.8,"dec":0}},
  {"type":"tag","start":113.6,"end":116.2,"title":"28 JAHRE","sub":"AN DER SPITZE ALASKAS","count":{"to":28,"fmt":"{} JAHRE","dur":0.8,"dec":0}},
  {"type":"tag","start":131.0,"end":134.5,"title":"1802","sub":"DIE FESTUNG BRENNT"},
  {"type":"lower","start":145.4,"end":149.8,"title":"NOWO-ARCHANGELSK","sub":"heute: Sitka"},
  {"type":"tag","start":159.6,"end":163.3,"title":"PARIS DES PAZIFIKS","sub":"SITKA"},
  {"type":"tag","start":167.7,"end":171.6,"title":"NICHTS ZU ESSEN","sub":""}],
 "sfx":[{"kind":"whoosh","at":24.4,"vol":0.2},{"kind":"whoosh","at":61.5,"vol":0.2},{"kind":"whoosh","at":120.1,"vol":0.2},
        {"kind":"boom","at":130.4,"vol":0.3},{"kind":"boom","at":140.8,"vol":0.35},{"kind":"riser","at":165.2,"vol":0.14},
        {"kind":"boom","at":167.42,"vol":0.25}],
 "ambience":[{"type":"wind","start":19.1,"end":24.5,"vol":0.07},{"type":"wind","start":34.6,"end":40.5,"vol":0.05},
             {"type":"wind","start":98.8,"end":104.6,"vol":0.07},{"type":"fire","start":130.4,"end":136.9,"vol":0.08}],
 "music":{"file":"sound/bed_teil5.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil5_shots.json','w'),indent=1,ensure_ascii=False)
