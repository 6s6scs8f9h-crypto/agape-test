import re, segno, io, pathlib
B = pathlib.Path(__file__).parent
IMG = (B / 'img').as_uri()
FONTS = pathlib.Path('/home/user/3r-website/assets/fonts').as_uri()
SITE = 'https://3rmaison.com/'

def qr(url, dark='#071a33', light=None):
    q = segno.make(url, error='m')
    buf = io.BytesIO()
    q.save(buf, kind='svg', scale=4, border=0, dark=dark, light=light, xmldecl=False, svgns=True)
    s = buf.getvalue().decode()
    s = re.sub(r'width="\d+" height="\d+"', '', s, count=1)
    return s

mapsvg = (B / 'img/reach-map.svg').read_text()
mapsvg = mapsvg.replace('</style>', '.arc{animation:none!important;stroke-dashoffset:0!important}.pulse{display:none}</style>')

africa = mapsvg.replace('viewBox="20 8 180 84"', 'viewBox="78 18 76 68"', 1)
for end in ('Q78.5 32.0 62 33.77', 'Q99.5 63.0 77.5 74.48', 'Q149.2 55.5 166 59.76'):
    africa = re.sub(r'<path class="arc"[^>]*d="M[0-9. ]+' + re.escape(end) + r'"/>', '', africa)
for c in ('cx="62" cy="33.77"', 'cx="77.5" cy="74.48"', 'cx="166" cy="59.76"'):
    africa = re.sub(r'<circle class="end" ' + c + r'[^>]*/>', '', africa)
# label positions (viewBox 20 8 180 84)
def pos(x, y): return f'left:{(x-20)/180*100:.2f}%;top:{(y-8)/84*100:.2f}%'

T = {}
def nb(x):
    if isinstance(x, str):
        return re.sub(r' ([:;?!%])', '\u202f\\1', x).replace(' Md ', '\u00a0Md\u00a0').replace('« ', '«\u202f')
    if isinstance(x, tuple): return tuple(nb(i) for i in x)
    if isinstance(x, list): return [nb(i) for i in x]
    return x
def t(key, en, fr): T[key] = {'en': en, 'fr': nb(fr)}

t('brand', '3R, Portrait of a House', '3R, portrait d’une maison')
t('cover_title', 'Rigorous,<br>Responsible,<br>Respectful', 'Rigoureux,<br>Responsables,<br>Respectueux')
t('cover_sub', 'A merchant house for Africa and the Indian Ocean', 'Une maison de négoce pour l’Afrique et l’océan Indien')

# p2 opening
t('open_h', 'Rigorous, responsible, respectful', 'Rigoureux, responsables, respectueux')
t('open_lead', 'Three commitments guide how we serve. Each one depends on the other two.',
  'Trois engagements guident notre manière de servir. Chacun dépend des deux autres.')
t('open_rows', [
  ('Rigorous', 'We read before we act. Every recommendation rests on evidence, every structure on numbers that hold, and every judgement on the ground as it is, not as we would like it to be.'),
  ('Responsible', 'We answer for what we advise. A mandate carries our name, and we measure success by what still stands years after the signature.'),
  ('Respectful', 'We serve people before transactions: the communities a project touches, the institutions that govern it and the partners who carry it with us.'),
], [
  ('Rigoureux', 'Nous lisons avant d’agir. Chaque recommandation repose sur des faits, chaque montage sur des chiffres qui tiennent, et chaque jugement sur le terrain tel qu’il est, non tel que nous le voudrions.'),
  ('Responsables', 'Nous répondons de nos conseils. Un mandat engage notre nom, et nous mesurons la réussite à ce qui tient encore des années après la signature.'),
  ('Respectueux', 'Nous servons les personnes avant les transactions : les communautés que touche un projet, les institutions qui le gouvernent et les partenaires qui le portent avec nous.'),
])
t('open_caption', 'The Indian Ocean, where our story begins', 'L’océan Indien, là où commence notre histoire')

# p3 charter
t('ch_h', 'Our Charter', 'Notre Charte')
t('ch_rows', [
  ('Who we are', 'A house owned by a family and accountable to its name. We are free to take the long view, and we hold ourselves to it.'),
  ('What we do', 'We help those who build the region, governments, investors and enterprises, turn intention into projects that can be financed, and projects into assets that last.'),
  ('How we act', 'With discretion in counsel, candour in judgement and constancy in commitment. We take on a mandate only when we can add to it and stand behind it.'),
], [
  ('Qui nous sommes', 'Une maison détenue par une famille et responsable de son nom. Nous sommes libres de voir loin, et nous nous y tenons.'),
  ('Ce que nous faisons', 'Nous aidons ceux qui bâtissent la région, gouvernements, investisseurs et entreprises, à transformer une intention en projet finançable, puis un projet en actif durable.'),
  ('Notre manière d’agir', 'Avec discrétion dans le conseil, franchise dans le jugement et constance dans l’engagement. Nous n’acceptons un mandat que si nous pouvons y apporter une valeur réelle et en répondre.'),
])

# p4 figures
t('fig_eyebrow', 'The region in figures', 'La région en chiffres')
t('fig_h', 'The ground we read', 'Le terrain que nous lisons')
t('fig_lead', 'The capital is already in the region. The question now is who will give it a structure.',
  'Le capital est déjà dans la région. La question est désormais de savoir qui saura lui donner une structure.')
t('figs', [
  ('~70%', 'Africa’s share of the world’s cobalt production', 'World Economic Forum'),
  ('-23%', 'Fall in official development assistance in 2025, the largest on record', 'OECD'),
  ('USD 124bn', 'Sent home by Africans living abroad in 2025', 'United Nations, IFAD'),
  ('USD 777bn', 'Pension and insurance assets across 28 African countries', 'Africa Finance Corporation'),
  ('2.8%', 'Insurance premiums as a share of Africa’s GDP, against about 7% worldwide', 'Swiss Re Institute'),
  ('~30%', 'Africa’s share of the world’s critical mineral reserves', 'World Economic Forum'),
  ('USD 1.4tr', 'Mobile money payments in sub-Saharan Africa in 2025, about three-quarters of the world total', 'GSMA'),
  ('58%', 'Adults in sub-Saharan Africa with a financial account in 2024, up from 49% in 2021', 'World Bank, Global Findex'),
], [
  ('~70 %', 'Part de l’Afrique dans la production mondiale de cobalt', 'Forum économique mondial'),
  ('-23 %', 'Baisse de l’aide publique au développement en 2025, la plus forte jamais enregistrée', 'OCDE'),
  ('124 Md USD', 'Envoyés par les Africains de l’étranger vers leur pays en 2025', 'Nations unies, FIDA'),
  ('777 Md USD', 'Actifs des fonds de pension et des assureurs dans 28 pays africains', 'Africa Finance Corporation'),
  ('2,8 %', 'Primes d’assurance rapportées au PIB africain, contre environ 7 % dans le monde', 'Swiss Re Institute'),
  ('~30 %', 'Part de l’Afrique dans les réserves mondiales de minerais critiques', 'Forum économique mondial'),
  ('1\u00a0400 Md USD', 'Paiements par mobile money en Afrique subsaharienne en 2025, environ les trois quarts du total mondial', 'GSMA'),
  ('58 %', 'Adultes d’Afrique subsaharienne titulaires d’un compte financier en 2024, contre 49 % en 2021', 'Banque mondiale, Global Findex'),
])
t('fig_note', 'Figures as cited, with full references, in our annual Perspectives (December 2026).',
  'Chiffres cités, avec leurs références complètes, dans nos Perspectives annuelles (décembre 2026).')

# p5 message
t('msg_eyebrow', 'Excerpts from the Executive Director’s message', 'Extraits du message du Directeur exécutif')
t('msg_quote', 'The region no longer needs to be convinced of its potential. It needs partners who stay.',
  'La région n’a plus besoin d’être convaincue de son potentiel. Elle a besoin de partenaires qui restent.')
t('msg_body', [
  'A different chapter has opened. Aid is receding, and with it the habit of waiting for others to decide what gets built. In its place comes a harder and more honest question: what can the region finance, govern and sustain on its own terms?',
  'Our answer is patient work. We read each situation before we speak, we bring together people who would not otherwise sit at the same table, and we stay with a project through the years it takes to deliver. That is slower than a transaction. It is also what lasts.',
  'I am grateful to those who have placed their trust in us, and I look forward to the work ahead.',
], [
  'Un autre chapitre s’est ouvert. L’aide recule, et avec elle l’habitude d’attendre que d’autres décident de ce qui sera bâti. À sa place vient une question plus exigeante et plus honnête : que peut la région financer, gouverner et faire durer à ses propres conditions ?',
  'Notre réponse est un travail patient. Nous lisons chaque situation avant de parler, nous réunissons des personnes qui ne se seraient pas assises à la même table, et nous accompagnons un projet pendant toutes les années que demande sa réalisation. C’est plus lent qu’une transaction. C’est aussi ce qui dure.',
  'Je remercie celles et ceux qui nous ont accordé leur confiance, et je me réjouis du travail qui nous attend.',
])
t('msg_role', 'Executive Director, 3R Geoeconomic Architects', 'Directeur exécutif, 3R Geoeconomic Architects')

# p6 who we serve
t('srv_eyebrow', 'Our engagement', 'Notre engagement')
t('srv_h', 'Those we serve', 'Ceux que nous accompagnons')
t('srv_lead', 'Three families of partners, one standard of care.', 'Trois familles de partenaires, une même exigence.')
t('srv', [
  ('Sovereigns and public institutions', 'Ministries, agencies, public enterprises and regional bodies.', 'Clear options, credible partners and projects that outlast the political cycle.'),
  ('Investors and financiers', 'Development finance institutions, pension funds, banks, funds and family offices.', 'Projects they can underwrite, an honest reading of risk and a counterpart who stays after signature.'),
  ('Enterprises and family groups', 'Companies entering or growing in the region, and families preparing the next generation.', 'The right doors, in the right order, with continuity from one stage to the next.'),
], [
  ('États et institutions publiques', 'Ministères, agences, entreprises publiques et organisations régionales.', 'Des options claires, des partenaires crédibles et des projets qui survivent au cycle politique.'),
  ('Investisseurs et financeurs', 'Institutions de financement du développement, fonds de pension, banques, fonds et family offices.', 'Des projets finançables, une lecture honnête du risque et un interlocuteur qui reste après la signature.'),
  ('Entreprises et groupes familiaux', 'Entreprises qui s’implantent ou grandissent dans la région, et familles qui préparent la génération suivante.', 'Les bonnes portes, dans le bon ordre, avec une continuité d’une étape à l’autre.'),
])
t('srv_ask', 'What they ask of us', 'Ce qu’ils attendent de nous')

# p7 risk
t('risk_eyebrow', 'Managing risk', 'Maîtrise des risques')
t('risk_h', 'Guarding the trust placed in us', 'Préserver la confiance qui nous est accordée')
t('risk_lead', 'A merchant house lends its name to every mandate. We choose them accordingly.',
  'Une maison de négoce engage son nom dans chaque mandat. Nous les choisissons en conséquence.')
t('risk_box', 'Our mandate principles', 'Nos principes d’acceptation des mandats')
t('risk_stmts', [
  'We accept a mandate only where we can add value that is real for the client and the region.',
  'We decline any mandate whose purpose or beneficiaries we cannot see clearly.',
  'Our advocacy is open and lawful. We do not trade on influence.',
  'We avoid conflicts of interest, and disclose any that may arise.',
  'We prefer fewer mandates, held well, to many held lightly.',
], [
  'Nous n’acceptons un mandat que si nous pouvons y apporter une valeur réelle, pour le client comme pour la région.',
  'Nous déclinons tout mandat dont l’objet ou les bénéficiaires ne sont pas clairement identifiés.',
  'Notre plaidoyer est transparent et conforme au droit. Nous ne monnayons pas l’influence.',
  'Nous évitons les conflits d’intérêts et signalons ceux qui pourraient survenir.',
  'Nous préférons peu de mandats bien tenus à beaucoup de mandats tenus à la légère.',
])
t('risk_pillars_h', 'The risks we watch', 'Les risques que nous surveillons')
t('risk_pillars', [
  ('Integrity', 'Know who we work with and for, and why.'),
  ('Political', 'Read the cycle, and build for more than one.'),
  ('Financial', 'Structures that hold when rates and currencies move.'),
  ('Execution', 'Realistic timelines, named owners, steady follow-through.'),
  ('Reputation', 'Act each day as if the work were public.'),
], [
  ('Intégrité', 'Savoir avec qui et pour qui nous travaillons, et pourquoi.'),
  ('Politique', 'Lire le cycle, et bâtir pour plus d’un cycle.'),
  ('Financier', 'Des montages qui tiennent quand taux et devises bougent.'),
  ('Exécution', 'Des calendriers réalistes, des responsables nommés, un suivi constant.'),
  ('Réputation', 'Agir chaque jour comme si le travail était public.'),
])

# p8 stewardship
t('st_eyebrow', 'Stewardship', 'Responsabilité')
t('st_h', 'Building what lasts', 'Bâtir ce qui dure')
t('st_lead', 'Three pathways guide the projects we choose to carry.', 'Trois orientations guident les projets que nous choisissons de porter.')
t('st', [
  ('Value at home', 'Processing, transformation and local suppliers, so that more of the value of the region’s land and resources is created in the region.'),
  ('Power and connection', 'Energy, transport and digital networks: the conditions on which every other investment depends.'),
  ('Resilience', 'Insurance, long-term savings and adaptation to climate, so that a single shock does not erase a decade of progress.'),
], [
  ('La valeur sur place', 'Transformation, industrie et fournisseurs locaux, pour qu’une plus grande part de la valeur des terres et des ressources de la région y soit créée.'),
  ('Énergie et connexion', 'Énergie, transport et réseaux numériques : les conditions dont dépend tout autre investissement.'),
  ('Résilience', 'Assurance, épargne longue et adaptation au climat, pour qu’un seul choc n’efface pas dix ans de progrès.'),
])

# p9 how we work
t('hw_eyebrow', 'How we work', 'Notre méthode')
t('hw_h', 'How a mandate unfolds', 'Le déroulé d’un mandat')
t('hw_lead', 'Five stages, one counterpart from the first conversation to delivery.', 'Cinq étapes, un seul interlocuteur de la première conversation à la livraison.')
t('hw', [
  ('Listen', 'A first conversation, in confidence, to understand the ambition and its constraints.'),
  ('Read', 'An independent reading of the ground: actors, rules, risks and timing.'),
  ('Design', 'A structure that a financier can underwrite and an authority can approve.'),
  ('Convene', 'The right partners at the table, in the right order.'),
  ('Deliver', 'Presence through negotiation, closing and the first years of operation.'),
], [
  ('Écouter', 'Une première conversation, en toute confidentialité, pour comprendre l’ambition et ses contraintes.'),
  ('Lire', 'Une lecture indépendante du terrain : acteurs, règles, risques et calendrier.'),
  ('Concevoir', 'Un montage qu’un financeur peut accepter et qu’une autorité peut approuver.'),
  ('Réunir', 'Les bons partenaires autour de la table, dans le bon ordre.'),
  ('Livrer', 'Une présence pendant la négociation, le bouclage et les premières années d’exploitation.'),
])
t('hw_caption', 'Built to endure: the region’s new landmarks are designed for generations', 'Bâtir pour durer : les nouveaux repères de la région sont conçus pour des générations')

# p10 purpose
t('pu_h', 'Our Purpose', 'Notre raison d’être')
t('pu_big', 'So that what we build outlasts us', 'Pour que ce que nous bâtissons nous survive')
t('pu_rows', [
  ('Purpose', 'So that what we build outlasts us.'),
  ('Mission', 'To help the region finance, govern and build its own future, with partners worthy of its trust.'),
  ('Horizon', 'Projects measured in decades, relationships measured in generations.'),
  ('Family motto', 'Lux, Curia, Humilitas, the motto of the founding family: light, counsel and humility.'),
], [
  ('Raison d’être', 'Pour que ce que nous bâtissons nous survive.'),
  ('Mission', 'Aider la région à financer, gouverner et bâtir son propre avenir, avec des partenaires dignes de sa confiance.'),
  ('Horizon', 'Des projets qui se mesurent en décennies, des relations qui se mesurent en générations.'),
  ('Devise familiale', 'Lux, Curia, Humilitas, la devise de la famille fondatrice : la lumière, le conseil et l’humilité.'),
])
t('pu_caption', 'The baobab: an old tree and a young one, sharing the same roots', 'Le baobab : un arbre ancien et un jeune arbre, nourris des mêmes racines')

# p11 ideas
t('id_eyebrow', 'Thought leadership', 'Réflexion')
t('id_h', 'Ideas that inform our work', 'Les idées qui nous inspirent')
t('id_lead', 'We publish what we learn. Scan a code to read on.', 'Nous publions ce que nous apprenons. Scannez un code pour poursuivre la lecture.')
t('id_cards', [
  ('Annual outlook', '2027 Perspectives', 'Our annual outlook: seven perspectives on the forces shaping the region, from pension savings to critical minerals.', 'perspectives/2027-perspectives.html'),
  ('3R Reflections', 'Beyond the cost of borrowing', 'Why Africa’s capital debate must also become an equity debate, with lessons from Singapore, the Gulf and Mauritius.', 'blog/au-dela-du-cout-de-l-emprunt.html'),
  ('3R Reflections', 'Capital as statecraft', 'Sovereign wealth, economic diplomacy and the new architecture of capital, and what it means for financiers.', 'blog/le-capital-comme-art-de-gouverner.html'),
], [
  ('Perspectives annuelles', 'Perspectives 2027', 'Notre regard annuel : sept perspectives sur les forces qui façonnent la région, de l’épargne retraite aux minerais critiques.', 'perspectives/2027-perspectives.html?lang=fr'),
  ('Réflexions 3R', 'Au-delà du coût de l’emprunt', 'Pourquoi le débat africain sur le capital doit aussi porter sur les fonds propres, avec les leçons de Singapour, du Golfe et de Maurice.', 'blog/au-dela-du-cout-de-l-emprunt.html?lang=fr'),
  ('Réflexions 3R', 'Le capital comme art de gouverner', 'Richesse souveraine, diplomatie économique et nouvelle architecture du capital, et ce que cela change pour les financeurs.', 'blog/le-capital-comme-art-de-gouverner.html?lang=fr'),
])
t('id_more', 'Also on 3rmaison.com: <i>Closing the K-shaped economy</i>, <i>Mapping Africa’s economic attractiveness</i>, essays by our advisors and contributing authors, and the <i>One Question with 3R</i> videos.',
  'Également sur 3rmaison.com : <i>Refermer l’économie en K</i>, <i>Cartographier l’attractivité économique de l’Afrique</i>, des essais de nos conseillers et auteurs associés, et les vidéos <i>One Question with 3R</i>.')

# p12 contact
t('ct_h', 'Contact information', 'Nous contacter')
t('ct_lead', 'Every engagement begins with a conversation in confidence.', 'Chaque engagement commence par une conversation en toute confidentialité.')
t('ct_map', 'Where we work: Africa and the Indian Ocean, connected to the world’s financial centres', 'Là où nous travaillons : l’Afrique et l’océan Indien, reliés aux grandes places financières')
t('ct_labels', ('Email', 'Website'), ('E-mail', 'Site'))

t('ct_visit', 'Scan to visit 3rmaison.com, where our essays and perspectives are published in English and French.', 'Scannez pour visiter 3rmaison.com, où nos essais et nos perspectives sont publiés en français et en anglais.')
# back cover
t('bc_tag', 'So that what we build outlasts us.', 'Pour que ce que nous bâtissons nous survive.')
t('bc_legal', 'This brochure is published by 3R for information only. It is not an offer, a solicitation or a recommendation, and it is not legal, tax or investment advice. Figures are those of the third parties cited. Photography from the author’s collection; illustrations by 3R. December 2026.',
  'Cette brochure est publiée par 3R à titre d’information uniquement. Elle ne constitue ni une offre, ni une sollicitation, ni une recommandation, ni un conseil juridique, fiscal ou en investissement. Les chiffres sont ceux des tiers cités. Photographies de la collection de l’auteur ; illustrations de 3R. Décembre 2026.')

CSS = open(B / 'style.css').read().replace('{FONTS}', FONTS)

def build(L):
    g = lambda k: T[k][L]
    n = [0]
    def foot(dark=False):
        n[0] += 1
        return f'<div class="foot{" foot--dark" if dark else ""}"><b>{n[0]}</b><span>{g("brand")}</span></div>'
    def page(cls, inner, dark=False, footer=True):
        f = foot(dark) if footer else (n.__setitem__(0, n[0]+1) or '')
        return f'<section class="page {cls}">{inner}{f}</section>'
    P = []
    # 1 cover
    P.append(page('cover', f'''
      <img class="cover__logo" src="{IMG}/logo-light.svg" alt="">
      <div class="cover__brand">{g("brand")}</div>
      <img class="cover__art" src="{IMG}/cover-art.jpg" alt="">
      <div class="cover__africa">{africa}</div>
      <h1 class="cover__title">{g("cover_title")}</h1>
      <div class="cover__bar"><p class="cover__sub">{g("cover_sub")}</p></div>
    ''', footer=False))
    # 2 opening
    rows = ''.join(f'<div class="vr"><h3>{a}.</h3><p>{b}</p></div>' for a, b in g('open_rows'))
    P.append(page('opening', f'''
      <div class="bleed" style="background-image:url({IMG}/beach.jpg)"><span class="cap">{g("open_caption")}</span></div>
      <div class="pad">
        <h2>{g("open_h")}</h2><p class="lead">{g("open_lead")}</p>
        <div class="verbs">{rows}</div>
      </div>'''))
    # 3 charter
    rows = ''.join(f'<div class="crow"><h4>{a}</h4><p>{b}</p></div>' for a, b in g('ch_rows'))
    P.append(page('charter', f'''
      <div class="full" style="background-image:url({IMG}/geneva-old-town.jpg)"></div>
      <div class="charter__box"><h2>{g("ch_h")}</h2>{rows}</div>''', dark=True))
    # 4 figures
    tiles = ''.join(f'<div class="tile"><div class="num">{a}</div><p>{b}</p><span class="src">{c}</span></div>' for a, b, c in g('figs'))
    P.append(page('figures pad', f'''
      <div class="eyebrow">{g("fig_eyebrow")}</div><h2>{g("fig_h")}</h2><p class="lead">{g("fig_lead")}</p>
      <div class="tiles">{tiles}</div>
      <div class="band" style="background-image:url({IMG}/arch.jpg)"></div>
      <p class="note">{g("fig_note")}</p>'''))
    # 5 message
    body = ''.join(f'<p>{p}</p>' for p in g('msg_body'))
    P.append(page('message pad', f'''
      <div class="eyebrow">{g("msg_eyebrow")}</div>
      <div class="msg">
        <div class="msg__side"><img src="{IMG}/rova-portrait.jpg" alt=""><div class="sig"><b>Rova R.</b><span>{g("msg_role")}</span></div></div>
        <div class="msg__main"><blockquote>{g("msg_quote")}</blockquote>{body}</div>
      </div>'''))
    # 6 who we serve
    cols = ['#0A2140', '#0459C8', '#3D86F0']
    blocks = ''.join(f'''<div class="seg"><div class="seg__head" style="background:{cols[i]}"><span>0{i+1}</span><h3>{a}</h3></div>
        <div class="seg__body"><p>{b}</p><div class="ask">{g("srv_ask")}</div><p>{c}</p></div></div>''' for i, (a, b, c) in enumerate(g('srv')))
    P.append(page('serve pad', f'''
      <div class="eyebrow">{g("srv_eyebrow")}</div><h2>{g("srv_h")}</h2><p class="lead">{g("srv_lead")}</p>
      <div class="segs">{blocks}</div>
      <div class="band band--tall" style="background-image:url({IMG}/cover-geneva.jpg)"></div>'''))
    # 7 risk
    st = ''.join(f'<li>{s}</li>' for s in g('risk_stmts'))
    pil = ''.join(f'<div class="pil"><h4>{a}</h4><p>{b}</p></div>' for a, b in g('risk_pillars'))
    P.append(page('risk pad', f'''
      <div class="eyebrow">{g("risk_eyebrow")}</div><h2>{g("risk_h")}</h2><p class="lead">{g("risk_lead")}</p>
      <div class="frame"><div class="frame__h">{g("risk_box")}</div><ol>{st}</ol></div>
      <h3 class="sub">{g("risk_pillars_h")}</h3><div class="pils">{pil}</div>'''))
    # 8 stewardship
    imgs = ['minerals.jpg', 'grid.jpg', 'beach.jpg']
    cards = ''.join(f'<div class="path"><div class="path__img" style="background-image:url({IMG}/{imgs[i]})"></div><div class="path__t"><span>0{i+1}</span><h3>{a}</h3><p>{b}</p></div></div>' for i, (a, b) in enumerate(g('st')))
    P.append(page('steward pad', f'''
      <div class="eyebrow">{g("st_eyebrow")}</div><h2>{g("st_h")}</h2><p class="lead">{g("st_lead")}</p>
      <div class="paths">{cards}</div>'''))
    # 9 how we work
    steps = ''.join(f'<div class="step"><div class="step__n">0{i+1}</div><div><h3>{a}</h3><p>{b}</p></div></div>' for i, (a, b) in enumerate(g('hw')))
    P.append(page('how', f'''
      <div class="pad"><div class="eyebrow">{g("hw_eyebrow")}</div><h2>{g("hw_h")}</h2><p class="lead">{g("hw_lead")}</p>
      <div class="steps">{steps}</div></div>
      <div class="bleed bleed--bottom" style="background-image:url({IMG}/dome.jpg)"><span class="cap">{g("hw_caption")}</span></div>'''))
    # 10 purpose
    rows = ''.join(f'<div class="prow"><h4>{a}</h4><p>{b}</p></div>' for a, b in g('pu_rows'))
    P.append(page('purpose pad', f'''
      <h2>{g("pu_h")}</h2><p class="big">{g("pu_big")}</p>
      <div class="purpose__grid"><figure><img src="{IMG}/leadership-baobab.png" alt=""><figcaption>{g("pu_caption")}</figcaption></figure>
      <div class="prows">{rows}</div></div>'''))
    # 11 ideas
    cards = ''.join(f'<div class="idea"><div class="idea__t"><span class="meta">{a}</span><h3>{b}</h3><p>{c}</p><span class="url">3rmaison.com{"" if u.endswith(".pdf") else "/"+u.split("?")[0]}</span></div><div class="qr">{qr(SITE+u)}</div></div>' for a, b, c, u in g('id_cards'))
    P.append(page('ideas ideas-pg pad', f'''
      <div class="eyebrow">{g("id_eyebrow")}</div><h2>{g("id_h")}</h2><p class="lead">{g("id_lead")}</p>
      <div class="ideas">{cards}</div><p class="more">{g("id_more")}</p>'''))
    # 12 contact
    labels = [('Dakar', 95, 51.1, 'l'), ('Abidjan', 102.5, 57.16, 'b'), ('Johannesburg', 121.5, 76.21, 'l'), ('Antananarivo', 132.5, 71.01, 'b'), ('Port Louis', 139, 71.88, 'r'),
              ('London', 105, 25.11, 'l'), ('Paris', 106, 26.85, 'r'), ('Geneva', 108.5, 29.44, 'r'), ('Dubai', 137.5, 45.03, 'r')]
    if L == 'fr':
        labels = [(dict(London='Londres', Geneva='Genève', Dubai='Dubaï').get(a, a), x, y, s) for a, x, y, s in labels]
    lab = ''.join(f'<span class="ml ml--{s}" style="{pos(x, y)}">{a}</span>' for a, x, y, s in labels)
    e, w = g('ct_labels')
    P.append(page('contact pad', f'''
      <h2>{g("ct_h")}</h2><p class="lead">{g("ct_lead")}</p>
      <div class="mapbox"><div class="map">{mapsvg}{lab}</div><p>{g("ct_map")}</p></div>
      <div class="cgrid">
        <div class="who"><b>Rova R.</b><span>{g("msg_role")}</span></div>
        <dl><dt>{e}</dt><dd><a href="mailto:rova@3rmaison.com">ROVA@3RMAISON.COM</a></dd>
        <dt>{w}</dt><dd><a href="{SITE}{'?lang=fr' if L=='fr' else ''}">3rmaison.com</a></dd></dl>
      </div>
      <div class="visit"><div class="qr">{qr(SITE + ('?lang=fr' if L=='fr' else ''))}</div><p>{g("ct_visit")}</p></div>'''))
    # 13 back
    P.append(page('back', f'''
      <div class="full" style="background-image:url({IMG}/beach.jpg)"></div><div class="veil"></div>
      <div class="back__in">
        <img src="{IMG}/logo-light.svg" alt="" class="back__logo">
        <p class="back__tag">{g("bc_tag")}</p>
        <div class="back__qr">{qr(SITE + ('?lang=fr' if L=='fr' else ''), dark='#ffffff')}</div>
        <p class="back__url">3rmaison.com</p>
        <p class="back__ct"><a href="mailto:rova@3rmaison.com" style="color:inherit;text-decoration:none">ROVA@3RMAISON.COM</a></p>
      </div>
      <p class="legal">{g("bc_legal")}</p>''', footer=False))
    title = g('brand')
    html = f'<!DOCTYPE html><html lang="{L}"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head><body>{"".join(P)}</body></html>'
    (B / f'brochure-{L}.html').write_text(html)

for L in ('en', 'fr'):
    build(L)
print('ok')
