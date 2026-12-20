import json,math
d=json.load(open('dl/mdg.geo.json'));g=d['features'][0]['geometry'] if 'features' in d else d['geometry']
polys=g['coordinates'];k=math.cos(math.radians(19))
pts=[(lon*k,-lat) for p in polys for lon,lat in p[0]]
minx=min(x for x,_ in pts);maxx=max(x for x,_ in pts);miny=min(y for _,y in pts);maxy=max(y for _,y in pts)
RED,GREEN='#FC3D32','#00A651'
def art(ox,oy,s,u):
    path=''.join('M'+' L'.join(f'{ox+(lon*k-minx)*s:.1f},{oy+(-lat-miny)*s:.1f}' for lon,lat in p[0])+' Z ' for p in polys)
    w=(maxx-minx)*s;h=(maxy-miny)*s
    X=lambda f:ox+f*w; Y=lambda f:oy+f*h
    # ribbon: crescent between two quadratic curves, sweeping from lower-left to upper-right
    def ribbon(y0,y1,c,thick,fill,op=1):
        # tapered crescent: both edges share the end points, bowing upward
        x0,x1=X(-0.05),X(1.08)
        return (f'<path d="M{x0:.1f},{Y(y0):.1f} C{X(.35):.1f},{Y(c):.1f} {X(.7):.1f},{Y(c-.06):.1f} {x1:.1f},{Y(y1):.1f} '
                f'C{X(.72):.1f},{Y(c-.06)+thick:.1f} {X(.32):.1f},{Y(c)+thick*1.15:.1f} {x0:.1f},{Y(y0):.1f} Z" fill="{fill}" opacity="{op}"/>')
    defs=f'''<clipPath id="c{u}"><path d="{path}"/></clipPath>
<linearGradient id="isl{u}" x1="0" x2=".6" y1="0" y2="1"><stop offset="0" stop-color="#1A4F9A"/><stop offset=".55" stop-color="#0D2F63"/><stop offset="1" stop-color="#081F45"/></linearGradient>
<linearGradient id="r{u}" x1="0" x2="1" y1="1" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity=".2"/><stop offset=".55" stop-color="{RED}"/><stop offset="1" stop-color="#FF6B5E"/></linearGradient>
<linearGradient id="g{u}" x1="0" x2="1" y1="1" y2="0"><stop offset="0" stop-color="{GREEN}" stop-opacity=".2"/><stop offset=".55" stop-color="{GREEN}"/><stop offset="1" stop-color="#3CCB7F"/></linearGradient>
<linearGradient id="w{u}" x1="0" x2="1" y1="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".1"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#fff"/></linearGradient>
<linearGradient id="edge{u}" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{RED}"/><stop offset=".5" stop-color="#ffffff"/><stop offset="1" stop-color="{GREEN}"/></linearGradient>
<filter id="sh{u}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur in="SourceAlpha" stdDeviation="{s*.14:.1f}"/><feOffset dy="{s*.1:.1f}"/><feComponentTransfer><feFuncA type="linear" slope=".5"/></feComponentTransfer><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''
    t=h*.045
    body=f'''<g filter="url(#sh{u})"><path d="{path}" fill="url(#isl{u})"/></g>
<g clip-path="url(#c{u})">
{ribbon(.70,.20,.50,t*1.3,f"url(#w{u})",.95)}
{ribbon(.80,.31,.62,t*1.6,f"url(#r{u})")}
{ribbon(.90,.42,.74,t*1.4,f"url(#g{u})")}
</g>
<path d="{path}" fill="none" stroke="url(#edge{u})" stroke-width="{max(1.5,s*.045):.1f}" stroke-linejoin="round"/>'''
    return defs,body,w,h
s=600*.86/(maxx-minx); defs,body,w,h=art(600*.07,40,s,'h'); H=int(h+90)
open('hero2.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="{H}" viewBox="0 0 600 {H}"><defs>{defs}</defs>{body}</svg>')
TW,TH=1440,810; s2=TH*.84/(maxy-miny); _,_,w2,h2=art(0,0,s2,'t')
defs2,body2,_,_=art((TW-w2)/2,(TH-h2)/2,s2,'t')
dots=''.join(f'<circle cx="{x}" cy="{y}" r="1.6" fill="#fff" opacity=".07"/>' for x in range(16,TW,32) for y in range(16,TH,32))
open('thumb2.svg','w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{TW}" height="{TH}" viewBox="0 0 {TW} {TH}"><defs>{defs2}<radialGradient id="bg" cx=".5" cy=".5" r=".55"><stop offset="0" stop-color="#173F78"/><stop offset="1" stop-color="#0A2140"/></radialGradient></defs><rect width="{TW}" height="{TH}" fill="url(#bg)"/>{dots}{body2}</svg>')
print(H)
