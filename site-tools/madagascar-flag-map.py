import json,math
d=json.load(open('dl/mdg.geo.json'));g=d['features'][0]['geometry'] if 'features' in d else d['geometry']
polys=g['coordinates']
k=math.cos(math.radians(19))
pts=[(lon*k,-lat) for p in polys for lon,lat in p[0]]
minx=min(x for x,_ in pts);maxx=max(x for x,_ in pts);miny=min(y for _,y in pts);maxy=max(y for _,y in pts)
RED,GREEN,WHITE='#FC3D32','#007E3A','#FFFFFF'
def island(ox,oy,s):
    path=''
    for p in polys:
        ring=p[0]
        path+='M'+' L'.join(f'{ox+(lon*k-minx)*s:.1f},{oy+(-lat-miny)*s:.1f}' for lon,lat in ring)+' Z '
    w=(maxx-minx)*s;h=(maxy-miny)*s
    return path,w,h
def art(ox,oy,s,uid):
    path,w,h=island(ox,oy,s)
    wb=w*0.36
    defs=f'''<clipPath id="c{uid}"><path d="{path}"/></clipPath>
<filter id="sh{uid}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="{s*0.12:.1f}"/><feOffset dx="{s*.06:.1f}" dy="{s*.1:.1f}"/><feComponentTransfer><feFuncA type="linear" slope=".45"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="sheen{uid}" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".18"/></linearGradient>'''
    body=f'''<g filter="url(#sh{uid})"><g clip-path="url(#c{uid})">
<rect x="{ox-5}" y="{oy-5}" width="{wb+5:.1f}" height="{h+10:.1f}" fill="{WHITE}"/>
<rect x="{ox+wb:.1f}" y="{oy-5}" width="{w-wb+10:.1f}" height="{h/2+5:.1f}" fill="{RED}"/>
<rect x="{ox+wb:.1f}" y="{oy+h/2:.1f}" width="{w-wb+10:.1f}" height="{h/2+10:.1f}" fill="{GREEN}"/>
<rect x="{ox-5}" y="{oy-5}" width="{w+10:.1f}" height="{h+10:.1f}" fill="url(#sheen{uid})"/>
</g></g>
<path d="{path}" fill="none" stroke="#FFFFFF" stroke-opacity=".85" stroke-width="{max(1.2,s*.025):.1f}" stroke-linejoin="round"/>'''
    return defs,body,w,h
# hero: transparent, 600 wide
s=600*0.86/(maxx-minx); W=600; 
defs,body,w,h=art(600*0.07,40,s,'h'); H=int(h+90)
open('hero.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{defs}</defs>{body}</svg>')
# thumb: 720x405 navy with dots
TW,TH=1440,810
s2=(TH*0.84)/(maxy-miny)
defs2,body2,w2,h2=art(0,0,s2,'t')
ox=(TW-w2)/2; oy=(TH-h2)/2
defs2,body2,_,_=art(ox,oy,s2,'t')
dots=''.join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff" opacity=".07"/>' for x in range(16,TW,32) for y in range(16,TH,32))
open('thumb.svg','w').write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}"><defs>{defs2}<radialGradient id="g" cx=".5" cy=".5" r=".55"><stop offset="0" stop-color="#1B4C8C"/><stop offset="1" stop-color="#0A2140"/></radialGradient></defs><rect width="{TW}" height="{TH}" fill="url(#g)"/>{dots}{body2}</svg>''')
print(W,H)
