import base64, io, json
from PIL import Image, ImageFilter, ImageOps, ImageEnhance
import numpy as np
import os; S=os.path.dirname(os.path.abspath(__file__))+'/'
def drawn(im):
    # natural photograph, lightly refined (no drawing effect)
    return ImageEnhance.Color(im).enhance(1.05)
src={'geneva':('photos/geneva.jpg',(70,450,1260,1335)),'geneva_l':('photos/geneva.jpg',(40,668,1260,1354)),'burj':('photos/burj.jpg',(0,0,1251,1560))}
js={}
for n,(f,box) in src.items():
    im=Image.open(S+f).convert('RGB').crop(box)
    im=im.resize((1400,round(im.height*1400/im.width)),Image.LANCZOS)
    d=drawn(im); pass
    buf=io.BytesIO(); d.save(buf,'JPEG',quality=80); js[n]='data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
open(S+'bg.js','w').write('window.BG='+json.dumps(js)+';')
print({k:len(v)//1024 for k,v in js.items()})
