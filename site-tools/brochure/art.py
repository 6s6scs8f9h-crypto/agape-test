from PIL import Image
import numpy as np
W,H=1680,1400
cv=np.zeros((H,W,4),float)
def place(img,x0,w,fade_l=0,fade_r=0,fade_b=0,pos=0.5):
    img=img.convert('RGB');s=H/img.height;img=img.resize((int(img.width*s),H))
    if img.width>w: off=int((img.width-w)*pos);img=img.crop((off,0,off+w,H))
    a=np.asarray(img).astype(float);h,ww=a.shape[:2]
    al=np.ones((h,ww));xs=np.arange(ww);ys=np.arange(h)
    if fade_l: al*=np.clip(xs/fade_l,0,1)[None,:]
    if fade_r: al*=np.clip((ww-xs)/fade_r,0,1)[None,:]
    if fade_b: al*=np.clip((h-ys)/fade_b,0,1)[:,None]
    al=al**1.3
    reg=cv[:,x0:x0+ww];A=reg[...,3]
    newA=al+A*(1-al)
    reg[...,:3]=(a*al[...,None]+reg[...,:3]*(A*(1-al))[...,None])/np.maximum(newA,1e-6)[...,None]
    reg[...,3]=newA
place(Image.open('ex/ob3-002.jpg'),0,980,fade_r=230,fade_b=520)
place(Image.open('ex/p27-000.jpg').crop((1440,0,2480,1800)),871,809,fade_l=230,fade_b=520,pos=0.0)
cv[...,3]*=255
Image.fromarray(np.clip(cv,0,255).astype('uint8'),'RGBA').save('img/cover-art.png',optimize=True)
