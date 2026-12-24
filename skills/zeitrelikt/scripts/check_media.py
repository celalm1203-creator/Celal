"""Compares media/ with plan.json: missing files, small or upright pictures, short clips, and contact sheets to LOOK at. usage: check_media.py"""
from zr_paths import *;import cv2
P=json.loads((PRJ/'plan.json').read_text());I=[];miss=[]
for p in P['parts']:
    n=0
    for s in p['shots']:
        if s['t']=='C': continue
        n+=1;k=f"S{p['id']}_{n:02}";f=media(k)
        if not f: miss.append(k);print(k,'MISSING  ',s['show']);continue
        d=''
        if f.lower().endswith(('mp4','mov','webm')): c=cv2.VideoCapture(f);N=c.get(7);r=c.get(5) or 25;d=f'{N/r:.0f}s';c.set(1,int(N/2));ok,i=c.read()
        else: i=cv2.imread(f);ok=i is not None
        if not ok: print(k,'CANNOT BE OPENED');continue
        h,w=i.shape[:2];b=' '.join(x for x in('small' if max(w/1920,h/1080)<.55 else '','upright' if h>w else '') if x)
        if b or d: print(k,f'{w}x{h}',d,b)
        z=min(380/w,232/h);i=cv2.resize(i,(int(w*z),int(h*z)),interpolation=cv2.INTER_AREA);t=__import__('numpy').full((270,384,3),34,'u1');t[2:2+i.shape[0],2:2+i.shape[1]]=i;cv2.putText(t,f'{k} {w}x{h} {d}',(6,258),0,.55,(255,255,255),1,cv2.LINE_AA);I.append(t)
import numpy as np
for q in range(0,len(I),25):
    g=I[q:q+25]
    while len(g)%5: g.append(g[0]*0)
    f=CACHE/f'media{q//25}.png';cv2.imwrite(str(f),np.vstack([np.hstack(g[a:a+5]) for a in range(0,len(g),5)]));print(f)
print('missing:',len(miss),miss)
