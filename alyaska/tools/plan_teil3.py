import json, subprocess, numpy as np
a = np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','assets/Teil3.mp3','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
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
END = 123.32
S = [("L3_01",0,"in"),("M3_01",2.80,None),("L3_02",7.84,"soft"),("L3_03",11.18,"in:0.5:0.4"),("M3_02",14.52,None),
     ("L3_04",17.58,"right"),("L3_05",20.64,"in"),("L3_06",22.42,"soft"),("L3_07",24.42,"in:0.5:0.4"),
     ("L3_08",26.56,"left"),("L3_09",30.60,"soft"),("L3_10",32.70,"in"),("L3_11",35.06,"right"),
     ("L3_12",39.44,"in"),("L3_13",41.76,"left"),("L3_14",45.40,"soft"),("M3_03",50.30,None),
     ("L3_15",53.80,"in"),("L3_16",56.88,"in:0.5:0.35"),("L3_17",61.16,"soft"),("L3_18",63.16,"in"),
     ("L3_19",64.68,"in:0.5:0.4"),("L3_20",66.40,"in:0.5:0.4"),("L3_21",71.30,"in"),("L3_22",73.22,"left"),
     ("L3_23",77.12,"right"),("L3_24",79.88,"in"),("L3_25",83.56,"right"),("L3_26",(86.02,False),"in"),
     ("L3_27",87.46,"in"),("L3_28",91.78,"in"),("L3_29",94.04,"in:0.5:0.4"),("L3_30",96.74,"in"),
     ("L3_31",102.12,"in:0.5:0.4"),("L3_32",106.50,"in:0.5:0.4"),("L3_33",109.68,"right"),("L3_34",112.44,"left"),
     ("L3_35",115.08,"in"),("L3_36",117.22,"soft"),("L3_37",119.92,"in")]
shots=[]
for sid,t,mv in S:
    st = 0.0 if t==0 else (cut_at(t[0],t[1]) if isinstance(t,tuple) else cut_at(t))
    shots.append({"id":sid,"start":st,**({"move":mv} if mv else {})})
for i,s in enumerate(shots):
    s["end"] = shots[i+1]["start"] if i+1<len(shots) else END
for s in shots: print(s["id"], s["start"], s["end"], round(s["end"]-s["start"],2))
plan = {"teil":3,"audio":"assets/Teil3.mp3","insert_pauses":[],"tail":2.2,"shots":shots,
 "overlays":[
  {"type":"lower","start":11.6,"end":14.4,"title":"ALEXEI TSCHIRIKOW","sub":"Kapitän der Sankt Paul, 1703–1748"},
  {"type":"tag","start":18.0,"end":20.5,"title":"11 MANN","sub":"EIN BOOT"},
  {"type":"tag","start":46.0,"end":49.6,"title":"15 MÄNNER","sub":"SPURLOS VERSCHWUNDEN"},
  {"type":"lower","start":77.6,"end":80.6,"title":"KAYAK ISLAND","sub":"20. Juli 1741"},
  {"type":"lower","start":106.9,"end":109.5,"title":"DIAZ","sub":""},
  {"type":"tag","start":117.4,"end":119.8,"title":"10 JAHRE","sub":"VORBEREITUNG"},
  {"type":"tag","start":122.2,"end":125.3,"title":"10 STUNDEN","sub":"FORSCHUNG"}],
 "sfx":[{"kind":"whoosh","at":2.7,"vol":0.2},{"kind":"whoosh","at":14.4,"vol":0.2},{"kind":"whoosh","at":50.2,"vol":0.2},
        {"kind":"boom","at":111.45,"vol":0.4}],
 "ambience":[{"type":"wind","start":7.8,"end":11.2,"vol":0.07},{"type":"wind","start":22.4,"end":34.0,"vol":0.06},
             {"type":"wind","start":45.4,"end":50.3,"vol":0.07},{"type":"fire","start":87.4,"end":94.0,"vol":0.06}],
 "music":{"file":"sound/bed_teil3.wav","vol":0.07,"fade_in":3,"fade_out":3}}
plan["overlays"][4]={"type":"lower","start":106.9,"end":109.5,"title":"STELLERS HÄHER","sub":"Cyanocitta stelleri"}
json.dump(plan,open('plan/teil3_shots.json','w'),indent=1,ensure_ascii=False)
