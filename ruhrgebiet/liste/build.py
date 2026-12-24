"""Times every shot against the real voiceover and writes the shot list. usage: build.py <dir with w01.json..> <dir with S1.mp3..>"""
import json,re,difflib,subprocess,sys,html,pathlib,numpy as np
H=pathlib.Path(__file__).parent;sys.path.insert(0,str(H));from shots import S
N=lambda s:re.sub(r'[^a-zäöüß0-9]','',s.lower());out=[]
for i,(title,L) in S.items():
    txt=(H.parent/'teile'/f'teil-{i:02}.txt').read_text();w=json.load(open(f'{sys.argv[1]}/w{i:02}.json'))
    dur=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{sys.argv[2]}/S{i}.mp3'],capture_output=True,text=True).stdout)
    a='';b='';tb=[]
    for x,s,e in w:
        for k,c in enumerate(N(x)): b+=c;tb.append(s+(e-s)*k/max(len(N(x)),1))
    a=N(txt);xs=[];ys=[]
    for m in difflib.SequenceMatcher(None,a,b,autojunk=False).get_matching_blocks():
        if m.size>=4: xs+=range(m.a,m.a+m.size);ys+=tb[m.b:m.b+m.size]
    pos=0;st=[]
    for q in L:
        j=txt.find(q[1],pos);assert j>=0,(i,q[1]);pos=j+1;st.append(float(np.interp(len(N(txt[:j])),xs,ys)))
    st[0]=0;n=0;sc=[]
    for k,q in enumerate(L):
        t1=st[k+1] if k+1<len(L) else dur;j=txt.find(q[1]);sec=t1-st[k];assert sec>.8,(i,q[1],sec)
        r=dict(t=q[0],cue=' '.join(txt[j:].split()[:6]).rstrip('.,:;?!'),az=q[2],a=st[k],s=sec)
        if q[0]!='C': n+=1;r.update(id=f'S{i}_{n:02}',q=q[3],p=(q[4]+', '+q[5]) if q[4] else '',m=q[6])
        sc.append(r)
    out.append(dict(i=i,h=title,d=dur,k=sc))
json.dump(out,open(H/'shots.json','w'),ensure_ascii=False,indent=1)
A=[s for o in out for s in o['k']];print({t:sum(s['t']==t for s in A) for t in 'VSRC'},sum(o['d'] for o in out),[(s.get('id','C'),s['cue'][:18],round(s['s'],1)) for s in A if s['s']>10 or s['s']<2.1])
