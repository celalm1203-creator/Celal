import sys;sys.path.insert(0,'../k');import os;os.chdir('../k');from bg import sr,depth;import cv2,numpy as np;os.chdir('../x')
def go(k):
    os.chdir('../k')
    if k=='aer': i=cv2.imread('../g/z/S13_08.jpg');h,w=i.shape[:2];i=i[:1080]
    if k=='zol': i=cv2.imread('../g/z/S1_06.jpg')[:1080]
    if k=='dor': i=cv2.imread('../g/z/S12_02.jpg')[180:1260];sk=cv2.GaussianBlur(cv2.medianBlur(i,31),(0,0),9);kk=np.clip((455-np.arange(1080))/70,0,1)[:,None,None];i=(i*(1-kk)+sk*kk).astype('u1')
    if k=='sky': i=cv2.imread('../g/z/S1_05.jpg')[180:1260]
    if k=='jet': i=cv2.imread('../g/z/S13_14.jpg')[:1080]
    if k=='fog': i=cv2.imread('../g/z/S13_16.jpg')[100:1180]
    if k=='tun': i=cv2.imread('../t/u2.png')[60:2304];i=cv2.resize(i[:int(4032*9/16)],(3840,2160),interpolation=cv2.INTER_AREA)
    d=depth(i)
    if k=='aer': i=cv2.resize(sr(i),(5760,3240),interpolation=cv2.INTER_AREA)
    elif k!='tun': i=cv2.resize(i,(2880,1620),interpolation=cv2.INTER_CUBIC)
    os.chdir('../x');cv2.imwrite(k+'.png',i);np.save(k+'.npy',d);print(k,i.shape,flush=True)
[go(k) for k in sys.argv[1:]]
