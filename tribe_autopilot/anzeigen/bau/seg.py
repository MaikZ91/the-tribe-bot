import sys,numpy as np,onnxruntime as ort
from PIL import Image,ImageOps
I='/home/user/the-tribe-bot/tribe_autopilot/images/'
for mod,sz,mean,std in (('human',320,(.485,.456,.406),(.229,.224,.225)),('isnet',1024,(.5,.5,.5),(1,1,1))):
    s=ort.InferenceSession(f'model/{mod}.onnx',providers=['CPUExecutionProvider'])
    for n in ('rooftop-gruppe','rooftop-vier','wandern-selfie-wald','weekend-starter-tisch'):
        im=ImageOps.exif_transpose(Image.open(I+n+'.jpg')).convert('RGB')
        a=np.asarray(im.resize((sz,sz),Image.LANCZOS)).astype(np.float32); a/=max(a.max(),1e-6)
        a=((a-np.array(mean))/np.array(std)).transpose(2,0,1)[None].astype(np.float32)
        p=s.run(None,{s.get_inputs()[0].name:a})[0][0,0]; p=(p-p.min())/(p.max()-p.min())
        Image.fromarray((p*255).astype(np.uint8)).resize(im.size,Image.LANCZOS).save(f'model/{mod}_{n}.png')
