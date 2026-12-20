"""Build one page per 'One Question with 3R' video from the homepage cards."""
import re, html, os
from bs4 import BeautifulSoup
ROOT='/home/user/3r-website'
PAGES={'own-resources':'end-of-year-message','prosperity':'lasting-prosperity',
       'indian-ocean':'indian-ocean-fragmented-economy','africa-model':'africa-economic-model'}
idx=open(f'{ROOT}/index.html').read()
soup=BeautifulSoup(idx,'html.parser')
vids=[]
for fig in soup.select('.vids figure.vid'):
    src=fig.select_one('source')['src']; key=re.search(r'one-question-(.*)\.mp4',src).group(1)
    meta=fig.select_one('.meta'); t=fig.select_one('h4')
    g=lambda el,l: ''.join(str(c) for c in el.select_one(f'[data-l="{l}"]').contents)
    vids.append(dict(key=key,page=PAGES[key],meta_en=g(meta,'en'),meta_fr=g(meta,'fr'),
        t_en=g(t,'en'),t_fr=g(t,'fr'),
        s_en=''.join(str(c) for c in fig.select_one('p[data-l="en"]').contents),
        s_fr=''.join(str(c) for c in fig.select_one('p[data-l="fr"]').contents)))
assert len(vids)==4
tpl=open(f'{ROOT}/legal.html').read()
head_end=tpl.index('<main id="main">'); foot=tpl[tpl.index('</main>'):]
txt=lambda s: html.escape(re.sub(r'<[^>]+>','',html.unescape(s)).replace('\u202f',' ').replace('\xa0',' '),quote=True)
for v in vids:
    h=tpl[:head_end]
    # paths: legal.html is at root, pages go in /videos/
    h=re.sub(r'(href|src)="(?!https?:|#|\.\./)([^"]+)"',r'\1="../\2"',h)
    T_en=f'{txt(v["t_en"])}, One Question with 3R'; T_fr=f'{txt(v["t_fr"])}, One Question with 3R'
    h=re.sub(r'<title>.*?</title>',f'<title>{T_en}</title>',h)
    h=re.sub(r'<meta name="title-en" content=".*?">',f'<meta name="title-en" content="{T_en}">',h)
    h=re.sub(r'<meta name="title-fr" content=".*?">',f'<meta name="title-fr" content="{T_fr}">',h)
    for k,val in (('description',v['s_en']),('description-en',v['s_en']),('description-fr',v['s_fr'])):
        h=re.sub(rf'<meta name="{k}" content=".*?">',f'<meta name="{k}" content="{txt(val)}">',h)
    url=f'https://3rmaison.com/videos/{v["page"]}.html'
    poster=f'https://3rmaison.com/assets/video/oq/one-question-{v["key"]}.jpg'
    og=f'''<meta property="og:type" content="video.other">
<meta property="og:site_name" content="3R Geoeconomic Architects">
<meta property="og:title" content="{txt(v["t_en"])}">
<meta property="og:description" content="{txt(v["s_en"])}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{poster}">
<meta property="og:image:width" content="540">
<meta property="og:image:height" content="960">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
'''
    h=h.replace('<link rel="icon"',og+'<link rel="icon"',1)
    h=h.replace('href="../index.html#insights"','href="../index.html#insights" aria-current="true"',1)
    others=[o for o in vids if o is not v]
    more=''.join(f'''<a class="vmore" href="{o["page"]}.html"><img src="../assets/video/oq/one-question-{o["key"]}.jpg" alt="" loading="lazy" width="540" height="960"><span class="meta"><span data-l="en">{o["meta_en"]}</span><span data-l="fr">{o["meta_fr"]}</span></span><span class="vmore__t"><span data-l="en">{o["t_en"]}</span><span data-l="fr">{o["t_fr"]}</span></span></a>''' for o in others)
    main=f'''<main id="main">
<section class="art-hero art-hero--blog">
  <div class="wrap">
    <div class="art-hero__text">
      <div class="crumbs"><a href="../index.html#videos"><span data-l="en">← One Question with 3R</span><span data-l="fr">← One Question with 3R</span></a></div>
      <div class="meta"><span data-l="en">{v["meta_en"]}</span><span data-l="fr">{v["meta_fr"]}</span></div>
      <h1 class="vh1" data-l="en">{v["t_en"]}</h1><h1 class="vh1" data-l="fr" lang="fr">{v["t_fr"]}</h1>
      <p class="byline">Rova Ratsimanetrimanana</p>
    </div>
  </div>
</section>
<section class="art-sec art-sec--blog">
  <div class="wrap vpage">
    <div class="vpage__player"><video controls controlslist="nodownload noplaybackrate noremoteplayback" disablepictureinpicture disableremoteplayback playsinline preload="metadata" poster="../assets/video/oq/one-question-{v["key"]}.jpg" width="540" height="960"><source src="../assets/video/oq/one-question-{v["key"]}.mp4" type="video/mp4"></video></div>
    <div class="vpage__text">
      <p class="lead" data-l="en">{v["s_en"]}</p>
      <p class="lead" data-l="fr" lang="fr">{v["s_fr"]}</p>
      <p class="vnote" data-l="en">In English, with English subtitles.</p>
      <p class="vnote" data-l="fr">En anglais, sous-titrée en anglais.</p>
      <button type="button" class="btn btn--ghost share" data-share data-en-done="Link copied" data-fr-done="Lien copié"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7M12 3v12M7 8l5-5 5 5"/></svg><span class="share__label"><span data-l="en">Share</span><span data-l="fr">Partager</span></span></button>
    </div>
  </div>
</section>
<section class="sec sec--paper">
  <div class="wrap">
    <div class="pubs-head" style="margin-top:0"><h3><span data-l="en">More from One Question with 3R</span><span data-l="fr">Autres épisodes de One Question with 3R</span></h3></div>
    <div class="vmores">{more}</div>
  </div>
</section>
'''
    os.makedirs(f'{ROOT}/videos',exist_ok=True)
    open(f'{ROOT}/videos/{v["page"]}.html','w').write(h+main+foot.replace('href="legal.html','href="../legal.html').replace('src="assets/','src="../assets/'))
    print('built',v['page'])
# homepage cards: link title and add a page link
for v in vids:
    src=f'assets/video/oq/one-question-{v["key"]}.mp4'
    i=idx.index(src); j=idx.index('</figure>',i)
    card=idx[i:j]
    if 'class="vid__page"' in card: continue
    card2=re.sub(r'<h4>(.*?)</h4>',lambda m:f'<h4><a href="videos/{v["page"]}.html">{m.group(1)}</a></h4>',card,count=1,flags=re.S)
    card2=card2.rstrip()
    card2=card2[:card2.rindex('</figcaption>')]+f'''  <a class="link vid__page" href="videos/{v["page"]}.html"><span data-l="en">Watch and share</span><span data-l="fr">Voir et partager</span></a>
        </figcaption>'''+card2[card2.rindex('</figcaption>')+len('</figcaption>'):]
    idx=idx[:i]+card2+'\n      '+idx[j:]
open(f'{ROOT}/index.html','w').write(idx)
