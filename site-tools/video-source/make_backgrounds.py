import base64, io, json
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
import numpy as np
import os; S=os.path.dirname(os.path.abspath(__file__))+'/'
def drawn(im):
    im=ImageEnhance.Color(im).enhance(1.15)
    sm=ImageOps.posterize(im.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.SMOOTH_MORE),5)
    gi=ImageOps.grayscale(im)
    b1=np.asarray(gi.filter(ImageFilter.GaussianBlur(1))).astype(float)
    b2=np.asarray(gi.filter(ImageFilter.GaussianBlur(3.5))).astype(float)
    ink=np.clip((b2-b1)*9,0,255)/255          # dark ink lines where detail is
    c=np.asarray(sm).astype(float)
    # lift toward paper a touch (watercolour feel), then ink lines
    c=c*0.88+255*0.06
    c=c*(1-0.85*ink[...,None])
    return Image.fromarray(np.clip(c,0,255).astype('uint8'))
src={'geneva':('photos/geneva.jpg',(0,450,1260,1335)),'geneva_l':('photos/geneva.jpg',(0,610,1260,1335)),'burj':('photos/burj.jpg',(0,0,1251,1560))}
js={}
for n,(f,box) in src.items():
    im=Image.open(S+f).convert('RGB').crop(box)
    im=im.resize((1400,round(im.height*1400/im.width)),Image.LANCZOS)
    d=drawn(im); pass
    buf=io.BytesIO(); d.save(buf,'JPEG',quality=80); js[n]='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
open(S+'bg.js','w').write('window.BG='+json.dumps(js)+';')
print({k:len(v)//1024 for k,v in js.items()})
