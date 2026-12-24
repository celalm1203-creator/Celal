import sys,os;sys.path.insert(0,'../k');os.chdir('../k');from bg import sr;os.chdir('../film');import cv2,numpy as np,onnxruntime as ort
# key: crop box in the source (fractions) to drop frames, captions and borders
B={'S2_05':(0,0,1,1),'S3_04':(.025,.045,.965,.955),'S3_05':(0,0,1,.955),'S4_01':(0,0,1,1),'S4_03':(.01,.01,.99,.99),'S4_05':(0,0,1,1),'S4_07':(.19,.09,.795,.80),'S5_01':(.27,.27,.73,.69),'S5_02':(.02,.03,.98,.97),'S5_03':(.0,.0,.985,1),'S5_04':(0,0,1,1),'S5_05':(0,0,1,1),'S5_07':(0,0,1,1),'S5_08':(.215,.02,.87,.86),'S6_01':(0,0,1,1),'S6_02':(.012,.015,.985,.965),'S6_03':(.10,.06,.95,.95),'S6_04':(0,0,1,1),'S7_01':(0,0,1,1),'S7_02':(0,0,1,1),'S7_03':(.01,.01,.99,.99),'S7_07':(0,0,1,1),'S8_01':(0,0,1,1),'S8_02':(0,0,1,1),'S8_04':(.0,.0,1,1),'S8_05':(.01,.01,.99,.99),'S8_06':(.0,.0,1,.84),'S8_07':(0,0,1,1),'S8_08':(0,0,1,1),'S9_01':(0,0,.955,1),'S9_03':(0,0,1,1),'S9_05':(0,0,1,1),'S9_06':(0,0,1,1),'S10_02':(0,0,1,1),'S10_03':(0,.0,1,1),'S10_04':(0,0,1,1),'S10_06':(0,0,1,1),'S11_01':(0,0,1,1),'S11_02':(0,0,1,1),'S11_03':(0,0,1,1),'S11_05':(0,0,1,1),'S11_06':(0,0,1,1),'S11_07':(0,0,1,1),'S11_08':(0,0,1,1),'S12_01':(0,0,1,1),'S12_02':(0,.10,1,1),'S13_01':(0,0,1,1),'S13_03':(0,0,1,1),'S13_04':(0,0,1,1),'S13_05':(0,0,1,1),'S13_06':(.0,.0,1,.97),'S13_07':(0,0,1,1),'S13_08':(0,0,1,1),'S13_09':(0,0,1,1),'S13_11':(0,0,1,1),'S13_12':(0,0,1,1),'S13_13':(0,0,1,1),'S13_14':(0,0,1,1),'S13_15':(.0,.0,1,1),'S13_16':(0,0,1,1),'S1_06':(0,0,1,1)}
os.makedirs('ph',exist_ok=True);o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('../t/dl/depth.onnx',o)
def go(k):
    if os.path.exists(f'ph/{k}.npy'): return
    f=f'dl/{k}.orig';i=cv2.imread(f) if os.path.exists(f) else None
    if i is None: i=cv2.imread(f'../g/z/{k}.jpg')
    h,w=i.shape[:2];a,b,c,d=B[k];i=i[int(b*h):int(d*h),int(a*w):int(c*w)];h,w=i.shape[:2]
    if k=='S8_06': i=cv2.resize(i,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    elif w<1500: a=sr(i);b=cv2.resize(i,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_CUBIC);q=.52 if w<1100 else .8;i=cv2.addWeighted(a,q,b,1-q,0)
    h,w=i.shape[:2];W=max(2880,int(1620*w/h)) if w/h>1 else 2400;i=cv2.resize(i,(W,round(h*W/w)),interpolation=cv2.INTER_AREA if w>W else cv2.INTER_CUBIC);h,w=i.shape[:2]
    x=cv2.resize(i,(int(700*min(1,w/h))//14*14 or 14,int(700*min(1,h/w))//14*14),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze();d=(d-d.min())/(np.ptp(d)+1e-6);d=cv2.resize(d,(960,round(960*h/w)));d=cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3))),(0,0),1.6)
    cv2.imwrite(f'ph/{k}.jpg',i,[1,95]);np.save(f'ph/{k}.npy',d.astype('f2'));print(k,i.shape,flush=True)
if __name__=='__main__':
    K=sys.argv[1:] if sys.argv[1][0]=='S' else list(B)[int(sys.argv[1])::4]
    for k in K: go(k)
