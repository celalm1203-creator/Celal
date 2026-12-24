import cv2,numpy as np,onnxruntime as o
s=o.InferenceSession('dl/depth.onnx')
R=[]
for i in range(1,7):
    im=cv2.imread(f't{i}.jpg')[:,:,::-1]/255.; x=cv2.resize(im,(924,532),interpolation=cv2.INTER_AREA)
    x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4')
    d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze(); d=(d-d.min())/(d.max()-d.min())
    d=cv2.resize(d,(1344,768),interpolation=cv2.INTER_CUBIC).clip(0,1); np.save(f'd{i}.npy',d.astype('f4')); R.append(cv2.resize((d*255).astype('u1'),(640,366)))
cv2.imwrite('depth.png',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]))
