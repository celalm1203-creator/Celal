import cv2,numpy as np,onnxruntime as ort,sys
o=ort.SessionOptions();o.intra_op_num_threads=1;s=ort.InferenceSession('../t/dl/depth.onnx',o);c=cv2.VideoCapture('../g/z/S1_04.mp4');a=int(sys.argv[1])
for n in range(0,106):
    k,i=c.read()
    if n%2 or (n//2)%4!=a: continue
    x=cv2.resize(i,(700,392),interpolation=cv2.INTER_AREA)[:,:,::-1]/255.;x=((x-[.485,.456,.406])/[.229,.224,.225]).transpose(2,0,1)[None].astype('f4');d=s.run(None,{s.get_inputs()[0].name:x})[0].squeeze();np.save(f'dm/{n:03}.npy',cv2.resize((d-d.min())/(d.max()-d.min()),(960,540)).astype('f2'))
