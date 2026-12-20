import math,random
W,H=1200,1600
random.seed(4)
b=[]
b.append(f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<defs>
<linearGradient id="sky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#06162E"/><stop offset=".62" stop-color="#0E2F5E"/><stop offset="1" stop-color="#1B4C8C"/></linearGradient>
<radialGradient id="glow" cx=".78" cy=".46" r=".35"><stop offset="0" stop-color="#7FB0F5" stop-opacity=".55"/><stop offset="1" stop-color="#7FB0F5" stop-opacity="0"/></radialGradient>
<linearGradient id="sail" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C9D8EE"/></linearGradient>
<linearGradient id="sea1" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#174A8E"/><stop offset="1" stop-color="#0A2752"/></linearGradient>
<linearGradient id="sea2" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0F3B78"/><stop offset="1" stop-color="#071C3D"/></linearGradient>
<linearGradient id="sea3" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#0A2D60"/><stop offset="1" stop-color="#051430"/></linearGradient>
</defs>
<rect width="{W}" height="{H}" fill="url(#sky)"/>
<rect width="{W}" height="{H}" fill="url(#glow)"/>''')
# stars
for _ in range(130):
    x,y=random.uniform(0,W),random.uniform(0,H*.45)
    b.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{random.choice([1,1,1.4,1.8])}" fill="#fff" opacity="{random.uniform(.15,.6):.2f}"/>')
# moon / guiding star
b.append('<g transform="translate(-240,180)"><circle cx="1120" cy="170" r="46" fill="#EAF1FB"/><circle cx="1120" cy="170" r="70" fill="#EAF1FB" opacity=".08"/><circle cx="1120" cy="170" r="100" fill="#EAF1FB" opacity=".05"/></g>')
# distant coast with lighthouse
b.append('<g transform="translate(-190,440)">');b.append('<path d="M900,470 C980,440 1040,452 1100,436 C1180,416 1260,430 1440,420 L1440,480 L900,480 Z" fill="#0B2447"/>')
b.append('<path d="M1235,436 L1243,370 L1255,370 L1263,436 Z" fill="#D6E2F3"/><rect x="1238" y="358" width="22" height="14" fill="#F5C451"/><path d="M1234,358 L1249,342 L1264,358 Z" fill="#D6E2F3"/>')
b.append('<path d="M1249,365 L1440,330 L1440,400 Z" fill="#F5C451" opacity=".14"/><path d="M1249,365 L960,320 L960,395 Z" fill="#F5C451" opacity=".10"/>');b.append('</g>')
# moon reflection
def wave(y0,amp,wl,ph,fill):
    pts=[]
    for x in range(-20,W+40,10):
        y=y0+amp*math.sin((x/wl)+ph)+amp*.35*math.sin((x/(wl*.43))+ph*1.7)
        pts.append(f'{x},{y:.1f}')
    return f'<path d="M{" L".join(pts)} L{W+40},{H} L-20,{H} Z" fill="{fill}"/>'
b.append(wave(920,12,70,0.3,'url(#sea1)'))
b.append('<g opacity=".35">'+''.join(f'<rect x="{950-w/2:.0f}" y="{940+i*13}" width="{w:.0f}" height="3" rx="1.5" fill="#EAF1FB"/>' for i,w in enumerate([120,90,140,70,100,50]))+'</g>')
# boat group (outrigger pirogue with sail) riding on middle wave
bx,by=500,1010
g=[]
# sail: Malagasy-style triangular sail on a mast
g.append(f'<path d="M{bx+10},{by-20} L{bx+18},{by-330} Z" stroke="#E6EDF7" stroke-width="7" stroke-linecap="round"/>')
g.append(f'<path d="M{bx+22},{by-320} Q{bx+190},{by-200} {bx+200},{by-40} L{bx+24},{by-34} Z" fill="url(#sail)"/>')
g.append(f'<path d="M{bx+22},{by-320} L{bx-120},{by-60} L{bx+6},{by-40} Z" fill="#AFC6E8"/>')
# hull
g.append(f'<path d="M{bx-230},{by-36} Q{bx-40},{by-6} {bx+250},{by-40} Q{bx+230},{by+8} {bx+150},{by+14} L{bx-160},{by+14} Q{bx-215},{by+6} {bx-230},{by-36} Z" fill="#E6EDF7"/>')
g.append(f'<path d="M{bx-200},{by-10} L{bx+220},{by-12}" stroke="#0459C8" stroke-width="6"/>')
# outrigger booms and float
g.append(f'<path d="M{bx-90},{by-24} L{bx-60},{by+60} M{bx+90},{by-24} L{bx+120},{by+60}" stroke="#C9D8EE" stroke-width="6" stroke-linecap="round"/>')
g.append(f'<rect x="{bx-110}" y="{by+54}" width="260" height="16" rx="8" fill="#C9D8EE"/>')
# standing figure steering with a long paddle at stern
fx,fy=bx-170,by-40
g.append(f'<circle cx="{fx}" cy="{fy-118}" r="15" fill="#F2F6FC"/>')
g.append(f'<path d="M{fx-14},{fy-100} L{fx+14},{fy-100} L{fx+10},{fy-44} L{fx-10},{fy-44} Z" fill="#F2F6FC"/>')
g.append(f'<path d="M{fx-8},{fy-46} L{fx-16},{fy} M{fx+8},{fy-46} L{fx+18},{fy}" stroke="#F2F6FC" stroke-width="10" stroke-linecap="round"/>')
g.insert(0,f'<path d="M{fx-22},{fy-128} L{fx-118},{fy+82}" stroke="#F5C451" stroke-width="7" stroke-linecap="round"/><path d="M{fx-118},{fy+82} l-20,26 l26,-4 z" fill="#F5C451"/>')
g.append(f'<path d="M{fx-10},{fy-94} L{fx-36},{fy-100} M{fx+8},{fy-90} Q{fx-20},{fy-60} {fx-56},{fy-28}" stroke="#F2F6FC" stroke-width="8" stroke-linecap="round" fill="none"/>')

b.append(f'<g transform="rotate(-3 {bx} {by})">'+''.join(g)+'</g>')
b.append(wave(1090,18,90,1.4,'url(#sea2)'))
# foam lines
for i in range(22):
    x=random.uniform(0,W); y=random.uniform(1120,1500)
    b.append(f'<path d="M{x:.0f},{y:.0f} q30,-10 60,0" stroke="#7FA7DE" stroke-width="3" fill="none" opacity="{random.uniform(.25,.55):.2f}" stroke-linecap="round"/>')
b.append(wave(1300,22,110,2.2,'url(#sea3)'))
b.append('</svg>')
open('pir-portrait.svg','w').write(''.join(b))
