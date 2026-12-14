import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil4.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 98.51
S = [("L4_01",0,"in"),("L4_02",2.84,"left"),("L4_03",5.80,"in:0.5:0.45"),("L4_04",9.46,"right"),
     ("M4_01",13.38,None),("L4_05",17.06,"in"),("L4_06",19.80,"left"),("L4_07",23.80,"in:0.5:0.4"),
     ("L4_08",26.48,"soft"),("M4_02",28.36,None),("L4_09",32.16,"right"),("L4_10",37.42,"in"),
     ("L4_11",40.28,"left"),("L4_12",43.78,"soft"),("L4_13",46.58,"right"),("L4_14",49.36,"in"),
     ("L4_15",52.54,"in:0.5:0.4"),("L4_16",56.78,"in"),("L4_17",60.38,"left"),("L4_18",63.38,"in"),
     ("L4_19",66.16,"soft"),("L4_20",71.92,"right"),("L4_21",75.38,"in"),("L4_22",77.94,"in:0.5:0.45"),
     ("L4_23",80.56,"left"),("L4_24",83.22,"right"),("M4_03",88.14,None),("L4_25",92.94,"in"),
     ("L4_26",95.52,"in")]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    shots.append({"id":sid,"start":st,**({"move":mv} if mv else {})})
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))
plan = {"teil":4,"audio":"assets/Teil4.mp3","insert_pauses":[],"tail":2.6,"shots":shots,
 "overlays":[
  {"type":"tag","start":4.9,"end":7.4,"title":"SKORBUT","sub":"VITAMINMANGEL"},
  {"type":"tag","start":24.1,"end":26.4,"title":"† VITUS BERING","sub":"DEZEMBER 1741"},
  {"type":"tag","start":40.5,"end":43.6,"title":"8 METER","sub":"MEHRERE TONNEN","count":{"to":8,"fmt":"{} METER","dur":1.0,"dec":0}},
  {"type":"lower","start":57.9,"end":60.3,"title":"STELLERSCHE SEEKUH","sub":"Hydrodamalis gigas"},
  {"type":"tag","start":66.5,"end":69.8,"title":"27 JAHRE","sub":"DANN AUSGEROTTET"},
  {"type":"lower","start":76.9,"end":80.3,"title":"SEEOTTER","sub":"Das dichteste Fell der Welt"},
  {"type":"tag","start":96.4,"end":100.9,"title":"HUNDERTE FELLE","sub":"AN BORD"}],
 "sfx":[{"kind":"whoosh","at":13.3,"vol":0.2},{"kind":"boom","at":16.1,"vol":0.3},{"kind":"whoosh","at":28.3,"vol":0.2},
        {"kind":"whoosh","at":88.0,"vol":0.2},{"kind":"riser","at":94.0,"vol":0.14}],
 "ambience":[{"type":"wind","start":0.0,"end":13.4,"vol":0.09},{"type":"wind","start":17.0,"end":26.4,"vol":0.06},
             {"type":"fire","start":49.3,"end":52.5,"vol":0.05},{"type":"fire","start":80.5,"end":83.2,"vol":0.05}],
 "music":{"file":"sound/bed_teil4.wav","vol":0.07,"fade_in":3,"fade_out":3}}
json.dump(plan,open('plan/teil4_shots.json','w'),indent=1,ensure_ascii=False)
