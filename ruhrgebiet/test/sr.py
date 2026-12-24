import cv2,numpy as np,onnxruntime as o,time
s=o.InferenceSession("dl/sr.onnx",(lambda q:(setattr(q,"intra_op_num_threads",1),q)[1])(o.SessionOptions())); a=s.get_inputs()[0]; print(a.name,a.shape,a.type)
S=[x for x in a.shape if isinstance(x,int) and x>3]; T=S[0] if S else 256; p=16
import sys
for i in map(int,sys.argv[1:]):
    t=time.time(); im=cv2.imread(f't{i}.jpg'); H,W=im.shape[:2]; st=T-2*p
    P=cv2.copyMakeBorder(im,p,p+T,p,p+T,cv2.BORDER_REFLECT); out=np.zeros((H*4+T*4,W*4+T*4,3),'u1')
    for y in range(0,H,st):
        for x in range(0,W,st):
            q=P[y:y+T,x:x+T,::-1].astype('f4').transpose(2,0,1)[None]/255
            r=s.run(None,{a.name:q.copy()})[0][0].transpose(1,2,0)[:,:,::-1]
            out[y*4:(y+st)*4,x*4:(x+st)*4]=(r[p*4:-p*4,p*4:-p*4].clip(0,1)*255+.5).astype('u1')
    out=out[:H*4,:W*4]; base=cv2.resize(im,(W*4,H*4),interpolation=cv2.INTER_CUBIC)
    out=cv2.addWeighted(out,.75,base,.25,0); cv2.imwrite(f'u{i}.png',cv2.resize(out,(W*3,H*3),interpolation=cv2.INTER_AREA)); print(i,time.time()-t,flush=True)
