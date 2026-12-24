"""Makes every photograph ready: enlarges small ones gently, computes depth. usage: prep_media.py [S1_02 ...]   crops.json: {"S4_07":[left,top,right,bottom] fractions}; nosr.json: keys whose faces must stay untouched"""
from zr_paths import *;import cv2,numpy as np,onnxruntime as ort,sys,subprocess
cv2.setNumThreads(1);J=lambda n,d:json.loads((PRJ/n).read_text()) if (PRJ/n).exists() else d;B=J('crops.json',{});NO=J('nosr.json',[]);o=ort.SessionOptions();o.intra_op_num_threads=1;f4=np.float32
def main(K):
    sd=ort.InferenceSession(str(HOME/'models/depth.onnx'),o);sr=ort.InferenceSession(str(HOME/'models/sr.onnx'),o);nm=sr.get_inputs()[0].name
    def big(im):
        h,w=im.shape[:2];T,p=256,16;st=T-2*p;P=cv2.copyMakeBorder(im,p,p+T,p,p+T,cv2.BORDER_REFLECT);r=np.zeros((h*4+T*4,w*4+T*4,3),'u1')
        for y in range(0,h,st):
            for x in range(0,w,st): q=sr.run(None,{nm:P[y:y+T,x:x+T,::-1].astype(f4).transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[:,:,::-1];r[y*4:(y+st)*4,x*4:(x+st)*4]=(q[p*4:-p*4,p*4:-p*4].clip(0,1)*255)
        return r[:h*4,:w*4]
    for k in K:
        src=media(k,('jpg','jpeg','png','webp'));f=CACHE/f'ph/{k}.npy'
        if not src: continue
        if f.exists() and f.stat().st_mtime>max(os.path.getmtime(src),*[os.path.getmtime(PRJ/n) for n in('crops.json','nosr.json') if (PRJ/n).exists()] or [0]): continue
        i=cv2.imread(src);h,w=i.shape[:2];a,b,c,d=B.get(k,(0,0,1,1));i=i[int(b*h):int(d*h),int(a*w):int(c*w)];w=i.shape[1]
        if w<1500 and k not in NO: u=big(i);q=.52 if w<1100 else .8;i=cv2.addWeighted(u,q,cv2.resize(i,(u.shape[1],u.shape[0]),interpolation=cv2.INTER_CUBIC),1-q,0)   # mixing keeps grain and honest faces
        h,w=i.shape[:2];W=max(2880,int(1620*w/h)) if w>h else 2400;i=cv2.resize(i,(W,round(h*W/w)),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC);h,w=i.shape[:2]
        x=cv2.resize(i,(int(700*min(1,w/h))//14*14 or 14,int(700*min(1,h/w))//14*14 or 14),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype(f4);d=sd.run(None,{sd.get_inputs()[0].name:x})[0].squeeze();d=(d-d.min())/(np.ptp(d)+1e-6);d=cv2.resize(d,(960,round(960*h/w)));d=cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3))),(0,0),1.6)
        cv2.imwrite(str(CACHE/f'ph/{k}.jpg'),i,[1,95]);np.save(f,d.astype('f2'));print(k,i.shape,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1: main(sys.argv[1:])
    else:
        K=sorted({f.stem for f in (PRJ/'media').iterdir() if f.suffix.lower() in('.jpg','.jpeg','.png','.webp')});n=min(4,os.cpu_count() or 2);P=[subprocess.Popen([sys.executable,__file__,*K[j::n]]) for j in range(n) if K[j::n]];sys.exit(max(p.wait() for p in P))
