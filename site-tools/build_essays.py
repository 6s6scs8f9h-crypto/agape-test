#!/usr/bin/env python3
"""Build the blog article pages of the 3R site from the converted essays."""
import re, html, subprocess, sys
from bs4 import BeautifulSoup, NavigableString

S = '/tmp/claude-0/s/361308165113/scratchpad/blog'
OUT = '/home/user/3r-website/blog'
AUTHOR = 'Dr Fenosoa A. Ratsimanetrimanana'


def soup(path):
    return BeautifulSoup(open(path, encoding='utf-8').read(), 'html.parser')


def text(el):
    return el.get_text(' ', strip=True)


def is_upper_label(s):
    s = s.strip()
    return 2 < len(s) < 60 and s == s.upper() and re.search(r'[A-ZÉÈ]', s)


def convert_tables(s):
    for t in list(s.find_all('table')):
        rows = t.find_all('tr')
        cells = [r.find_all(['td', 'th']) for r in rows]
        ncols = max((len(c) for c in cells), default=0)
        if len(rows) == 1 and ncols == 1:
            cell = cells[0][0]
            ps = cell.find_all('p') or [cell]
            aside = s.new_tag('aside', attrs={'class': 'callout'})
            first = text(ps[0])
            rest = ps
            if is_upper_label(first):
                lab = s.new_tag('small'); lab.string = first.capitalize()
                aside.append(lab); rest = ps[1:]
            for p in rest:
                np_ = s.new_tag('p')
                for ch in list(p.contents):
                    np_.append(ch)
                aside.append(np_)
            t.replace_with(aside)
            continue
        if len(rows) == 1 and ncols == 2 and text(cells[0][0]).upper().startswith('SCÉNARIO'):
            d = s.new_tag('div', attrs={'class': 'scen-head'})
            sm = s.new_tag('small'); sm.string = re.sub(r'\b(i{1,3}|iv|v)\b', lambda m: m.group(1).upper(), text(cells[0][0]).capitalize())
            h = s.new_tag('h3'); h.string = text(cells[0][1])
            d.append(sm); d.append(h)
            t.replace_with(d)
            continue
        # data table: drop colgroup widths, wrap for horizontal scroll
        for cg in t.find_all('colgroup'):
            cg.decompose()
        for el in t.find_all(True):
            for a in ('style', 'class', 'width'):
                if a in el.attrs and el.name != 'table':
                    del el.attrs[a]
        t.attrs = {}
        # unwrap single <p> inside cells
        for c in t.find_all(['td', 'th']):
            ps = c.find_all('p', recursive=False)
            if len(ps) == 1:
                ps[0].unwrap()
        w = s.new_tag('div', attrs={'class': 'tbl'})
        t.wrap(w)


def shift_headings(s, by):
    for lvl in range(6, 0, -1):
        for h in s.find_all(f'h{lvl}'):
            h.name = f'h{min(lvl + by, 6)}'


def clean(s):
    for el in s.find_all(True):
        for a in list(el.attrs):
            if a in ('style',) or (a == 'class' and 'kicker' not in (el.get('class') or []) and el.name in ('p', 'span', 'h1', 'h2', 'h3', 'h4', 'h5', 'li', 'ul', 'ol', 'blockquote', 'em', 'strong')):
                del el.attrs[a]
    # strip stray <span> wrappers
    for sp in s.find_all('span'):
        if not sp.attrs:
            sp.unwrap()
    # remove empty paragraphs
    for p in s.find_all('p'):
        if not text(p) and not p.find('img'):
            p.decompose()
    for hr in s.find_all('hr'):
        hr.decompose()


def nbsp_fr(h):
    # French typography: non-breaking space before ; : ! ? » and after «
    h = re.sub(r' ([;:!?»])', '\u00a0\\1', h)
    h = re.sub(r'« ', '«\u00a0', h)
    h = re.sub(r"(\w)'(\w)", '\\1\u2019\\2', h)
    return h


def toc_from(s, level='h2', prefix='s'):
    items = []
    for i, h in enumerate(s.find_all(level)):
        hid = f'{prefix}{i + 1}'
        h['id'] = hid
        k = h.find_previous_sibling()
        label = text(h)
        kt = k.get_text() if (k is not None and k.name == 'p' and 'kicker' in (k.get('class') or [])) else ''
        if kt.startswith('Chapitre'):
            label = kt.replace('Chapitre ', '') + '. ' + label
        elif kt.startswith('Annexe'):
            label = kt + ' : ' + label
        elif kt.startswith('Chapter'):
            label = kt.replace('Chapter ', '') + '. ' + label
        elif kt.startswith('Annex'):
            label = kt + ': ' + label
        items.append((hid, label.replace("'", '\u2019')))
    return items


def smart_en(s):
    """Curly quotes and apostrophes in English text nodes."""
    for tn in list(s.find_all(string=True)):
        if tn.parent.name in ('script', 'style'):
            continue
        t = str(tn)
        if '"' not in t and "'" not in t:
            continue
        t = re.sub(r'(^|[\s(\[\u2014-])"', '\\1\u201c', t)
        t = t.replace('"', '\u201d').replace("'", '\u2019')
        tn.replace_with(NavigableString(t))


def en_body(html_text, fig=None):
    s = BeautifulSoup(html_text, 'html.parser')
    smart_en(s)
    return s


def en_file(*names):
    return ''.join(open(f'{S}/en/{n}', encoding='utf-8').read() for n in names)


# ---------------------------------------------------------------- articles

def build_collectif():
    s = soup(f'{S}/collectif.html')
    first = s.find('h2')
    for el in list(first.find_previous_siblings()):
        el.decompose()
    clean(s)
    # pandoc puts the "pillar" statements in blockquotes: render them as sub-heads
    for bq in s.find_all('blockquote'):
        t = text(bq)
        if t.startswith(('Premier pilier', 'Second pilier')):
            h = s.new_tag('h3'); h.string = t.rstrip('.')
            bq.replace_with(h)
        elif t.startswith('La puissance organisationnelle naît'):
            bq.name = 'aside'; bq['class'] = 'callout callout--key'
    # final "ambition" section: keep as a highlighted block
    for h in s.find_all('h2'):
        if text(h).upper().startswith("L'AMBITION") or text(h).upper().startswith('L’AMBITION'):
            h.string = 'L’ambition des 6 C'
    for bq in s.select('li > blockquote'):
        bq.unwrap()
    se = en_body(en_file('le-pouvoir-du-collectif.html'))
    return dict(
        title_en='The power of the collective',
        sub_en='The 6 Cs of organisational strength',
        quote_en='Competence makes an organisation work. Collective strength allows it to make a difference. Integrity allows it to last.',
        body_en=str(se), toc_en=None,
        slug='le-pouvoir-du-collectif',
        title='Le pouvoir du collectif',
        sub='Les 6 C de la puissance organisationnelle',
        kicker_fr='Essai, organisation et leadership', kicker_en='Essay on organisation and leadership',
        quote='La compétence fait fonctionner une organisation. La puissance collective lui permet de faire la différence. L’intégrité lui permet de durer.',
        sum_en='From individual competence to collective intelligence: a framework of six dimensions (awareness, convictions, capacities, collaboration, contagion and credibility) for organisations that perform, earn trust and last.',
        sum_fr='De la compétence individuelle à l’intelligence collective : six dimensions (conscience, convictions, capacités, collaboration, contagion et crédibilité) pour des organisations performantes, crédibles et durables.',
        body=str(s), toc=None, image='collectif-hero.png', date=None)


def build_debout():
    s = soup(f'{S}/debout.html')
    first = s.find('h1')
    for el in list(first.find_previous_siblings()):
        el.decompose()
    convert_tables(s)
    shift_headings(s, 1)
    clean(s)
    for h in s.find_all(['h2', 'h3']):
        h.string = re.sub(r'\s+-\s+', ' : ', text(h))
    toc = toc_from(s, 'h2')
    se = en_body(en_file('debout-1.html', 'debout-2.html'))
    for h in se.find_all(['h2', 'h3']):
        h.string = re.sub(r'\s+-\s+', ': ', text(h))
    toc_en = toc_from(se, 'h2', 'e')
    return dict(
        title_en='The art of standing firm in a faltering world',
        sub_en='Vigilance, ethics, perseverance and reinvention: the four mainsprings of lasting resilience',
        quote_en='Resilience is not the art of enduring events without bending. It is the capacity to anticipate them, to come through them with discernment and to emerge clearer and stronger, without giving up one’s values.',
        body_en=str(se), toc_en=toc_en,
        slug='l-art-de-rester-debout',
        title='L’art de rester debout dans un monde qui vacille',
        sub='Vigilance, éthique, persévérance et réinvention : les quatre ressorts d’une résilience durable',
        kicker_fr='Essai de réflexion', kicker_en='Reflective essay',
        quote='La résilience n’est pas l’art de subir les événements sans plier. C’est la capacité de les anticiper, de les traverser avec discernement et d’en ressortir plus lucide et plus fort, sans renoncer à ses valeurs.',
        sum_en='Resilience is more than endurance. Four disciplines, vigilance, ethics, perseverance and reinvention, help people, organisations and institutions hold their course when the world becomes unstable.',
        sum_fr='La résilience ne se limite pas à l’endurance. Quatre exigences, la vigilance, l’éthique, la persévérance et la réinvention, pour garder le cap lorsque le monde devient instable.',
        body=str(s), toc=toc, image='debout-hero.png', date=None)


def build_2060():
    s = soup(f'{S}/m2060.html')
    first = s.find('h1')  # Note liminaire
    for el in list(first.find_previous_siblings()):
        el.decompose()
    # Sommaire: drop heading and TOC table, keep key numbers and express reading box
    som = [h for h in s.find_all('h1') if text(h) == 'Sommaire'][0]
    tabs = som.find_all_next('table', limit=3)
    toc_t, nums_t, express_t = tabs
    nums = [text(td) for td in nums_t.find_all(['td', 'th'])]
    stats = s.new_tag('div', attrs={'class': 'blog-stats'})
    for n in nums:
        m = re.match(r'(\S+)\s+(.*)', n)
        d = s.new_tag('div'); b = s.new_tag('b'); b.string = m.group(1); sp = s.new_tag('span'); sp.string = m.group(2)
        d.append(b); d.append(sp); stats.append(d)
    nums_t.replace_with(stats)
    toc_t.decompose()
    som.decompose()
    # images: map and timeline
    for img in s.find_all('img'):
        src = img['src']
        if src.endswith('image1.png'):
            # the map belongs to the cover; remove here
            (img.find_parent('p') or img).decompose()
        else:
            fig = s.new_tag('figure', attrs={'class': 'blog-fig'})
            ni = s.new_tag('img', attrs={'src': '../assets/img/blog/madagascar-2060-sequences.png', 'alt': img.get('alt', ''), 'loading': 'lazy', 'width': '1584', 'height': '682'})
            fig.append(ni)
            cap = s.new_tag('figcaption'); cap.string = 'Horizons indicatifs des séquences de transition.'
            fig.append(cap)
            (img.find_parent('p') or img).replace_with(fig)
    convert_tables(s)
    # chapter labels ("CHAPITRE 1", "ANNEXE I", "SYNTHÈSE"...) become kickers above headings
    for p in s.find_all('p'):
        if p.find_parent(['table', 'aside']):
            continue
        t = text(p)
        if t == 'REPÈRES':
            p.decompose(); continue
        if len(t) < 40 and t == t.upper() and re.search(r'[A-ZÉ]', t):
            p.attrs = {'class': 'kicker'}
            p.string = re.sub(r'\b(i{1,3}|iv|v)\b', lambda m: m.group(1).upper(), t.capitalize())
    shift_headings(s, 1)
    clean(s)
    toc = toc_from(s, 'h2')
    se = en_body(en_file(*[f'm2060-{i}.html' for i in range(1, 6)]))
    toc_en = toc_from(se, 'h2', 'e')
    return dict(
        title_en='Madagascar 2060',
        sub_en='What State, what territorial governance and what sharing of responsibilities for shared national prosperity?',
        quote_en='The strength of a State is not measured by the number of decisions it concentrates, but by its capacity to guarantee sovereign functions, organise solidarity and enable each territory to act effectively.',
        body_en=str(se), toc_en=toc_en,
        slug='madagascar-2060',
        title='Madagascar 2060',
        sub='Quel État, quelle gouvernance territoriale et quel partage des responsabilités pour une prospérité nationale partagée ?',
        kicker_fr='Note de réflexion stratégique, 5 novembre 2026', kicker_en='Strategic policy note, 5 November 2026',
        quote='La puissance d’un État ne se mesure pas à la quantité de décisions qu’il concentre, mais à sa capacité à garantir les fonctions souveraines, à organiser la solidarité et à faire agir efficacement chaque territoire.',
        sum_en='How Madagascar could share power between the State and its territories by 2060: three institutional scenarios (a deeply decentralised unitary State, autonomous provinces, a federal State) compared on cost, economics and constitutional implications.',
        sum_fr='Comment partager le pouvoir entre l’État et les territoires d’ici 2060 : trois scénarios institutionnels (État unitaire décentralisé, provinces autonomes, État fédéral) comparés sur les plans financier, économique et constitutionnel.',
        body=str(s), toc=toc, image='madagascar-2060-map.png', date='2026-11-05')


def md_to_html(path):
    return subprocess.run(['pandoc', path, '-f', 'markdown', '-t', 'html5', '--wrap=none'], capture_output=True, text=True, check=True).stdout


def build_silence():
    s = BeautifulSoup(md_to_html(f'{S}/silence.md'), 'html.parser')
    clean(s)
    for bq in s.find_all('blockquote'):
        if text(bq).startswith('Lecture stratégique'):
            bq.name = 'aside'; bq['class'] = 'callout callout--read'
    # infographic after the introduction
    intro_end = s.find_all('h2')[1]
    fig = BeautifulSoup('<figure class="blog-fig blog-fig--wide"><img src="../assets/img/blog/silence-habille-synthese.jpg" alt="Synthèse infographique : Le silence habillé, l’art souverain de parler pour ne rien dire" loading="lazy" width="1018" height="1553"><figcaption>Synthèse infographique.</figcaption></figure>', 'html.parser')
    intro_end.insert_before(fig)
    toc = toc_from(s, 'h2')
    se = BeautifulSoup(md_to_html(f'{S}/en/silence.md'), 'html.parser')
    clean(se)
    smart_en(se)
    for bq in se.find_all('blockquote'):
        if text(bq).startswith('Strategic reading'):
            bq.name = 'aside'; bq['class'] = 'callout callout--read'
    fig_en = BeautifulSoup('<figure class="blog-fig blog-fig--wide"><img src="../assets/img/blog/silence-habille-synthese.jpg" alt="Infographic summary of the essay, in French" loading="lazy" width="1018" height="1553"><figcaption>Infographic summary (in French).</figcaption></figure>', 'html.parser')
    se.find_all('h2')[1].insert_before(fig_en)
    toc_en = toc_from(se, 'h2', 'e')
    return dict(
        title_en='Dressed-up silence',
        sub_en='The sovereign art of speaking without saying anything, or how diplomatic language becomes, in skilled hands, an instrument of power',
        quote_en='Vagueness is noble only when it is inhabited by clear thinking.',
        body_en=str(se), toc_en=toc_en,
        slug='le-silence-habille',
        title='Le silence habillé',
        sub='L’art souverain de parler pour ne rien dire, ou comment la langue diplomatique devient, entre les mains de ceux qui savent, un instrument de pouvoir',
        kicker_fr='Note de réflexion, gouvernance et diplomatie', kicker_en='Reflection note on governance and diplomacy',
        quote='Le flou n’est noble que lorsqu’il est habité par une pensée claire.',
        sum_en='When does diplomatic restraint serve a decision, and when does it become a way of avoiding one? Five patterns of strategic language, seven principles and six disciplines for speech that keeps its integrity.',
        sum_fr='Quand la réserve diplomatique sert-elle une décision, et quand devient-elle une manière de l’éviter ? Cinq architectures du discours, sept principes et six disciplines pour une parole souveraine.',
        body=str(s), toc=toc, image='silence-habille-cover.jpg', date=None)


def key_callouts(s):
    for p in s.find_all('p'):
        kids = [c for c in p.contents if not (isinstance(c, NavigableString) and not c.strip())]
        if len(kids) == 1 and getattr(kids[0], 'name', None) == 'strong':
            a = s.new_tag('aside', attrs={'class': 'callout callout--key'})
            np_ = s.new_tag('p'); np_.string = kids[0].get_text()
            a.append(np_); p.replace_with(a)


def add_fig(s, startswith, src, alt, cap, w=1200, h=520):
    for p in s.find_all('p'):
        if p.get_text().startswith(startswith):
            f = BeautifulSoup(f'<figure class="blog-fig"><img src="../assets/img/blog/{src}" alt="{alt}" loading="lazy" width="{w}" height="{h}"><figcaption>{cap}</figcaption></figure>', 'html.parser')
            p.insert_after(f)
            return
    raise SystemExit('anchor not found: ' + startswith)


def build_leadership():
    s = soup(f'{S}/leadership.html')
    for p in s.find_all('p')[:3]:
        p.decompose()
    for h in s.find_all('h2'):
        del h['id']
    clean(s)
    key_callouts(s)
    add_fig(s, 'À ces trois conceptions', 'leadership-fig1-fr.png', 'Trois conceptions réductrices du pouvoir et l’approche plus exigeante qui doit les remplacer', 'Des conceptions réductrices du pouvoir à une approche plus exigeante.', 1200, 600)
    add_fig(s, 'Cette perspective implique', 'leadership-fig2-fr.png', 'Frise 2026-2060 : trois générations de dirigeants qui se chevauchent, et des institutions de plus en plus solides', 'Chaque génération transmet des institutions plus solides que celles dont elle a hérité.', 1200, 560)
    toc = toc_from(s, 'h2')
    se = en_body(en_file('leadership.html'))
    key_callouts(se)
    add_fig(se, 'These three conceptions', 'leadership-fig1-en.png', 'Three narrow conceptions of power and the more demanding approach that should replace them', 'From narrow conceptions of power to a more demanding approach.', 1200, 600)
    add_fig(se, 'This perspective means', 'leadership-fig2-en.png', 'Timeline 2026-2060: three overlapping generations of leaders, and institutions growing stronger', 'Each generation hands on institutions stronger than those it inherited.', 1200, 560)
    toc_en = toc_from(se, 'h2', 'e')
    return dict(
        title_en='Madagascar 2060: leadership as a national legacy',
        sub_en='From the providential leader to institutions that make good leadership more likely, more demanding and more lasting',
        quote_en='The true measure of leadership will be Madagascar’s capacity to become a nation that no longer depends on a few exceptional leaders to progress, but that knows how to prepare, empower and renew generations of leaders.',
        body_en=str(se), toc_en=toc_en,
        slug='madagascar-2060-leadership',
        title='Madagascar 2060 : le leadership comme héritage national',
        sub='Du dirigeant providentiel à des institutions qui rendent le bon leadership plus probable, plus exigeant et plus durable',
        kicker_fr='Essai, leadership et gouvernance', kicker_en='Essay on leadership and governance',
        quote='La véritable mesure du leadership sera la capacité de Madagascar à devenir une nation qui ne dépend plus de quelques dirigeants exceptionnels pour progresser, mais qui sait préparer, responsabiliser et renouveler des générations de dirigeants.',
        sum_en='Inspired by Tony Blair’s On Leadership: why Madagascar’s path to 2060 depends less on finding an exceptional leader than on building institutions that prepare, test and renew leadership from one generation to the next.',
        sum_fr='À partir de On Leadership de Tony Blair : pourquoi la trajectoire de Madagascar vers 2060 dépend moins d’un dirigeant exceptionnel que d’institutions capables de préparer, d’éprouver et de renouveler le leadership d’une génération à l’autre.',
        body=str(s), toc=toc, image='leadership-baobab.png', date='2026-12-20')


def build_mlrm():
    s = BeautifulSoup(open(f'{S}/mlrm-fr.html', encoding='utf-8').read(), 'html.parser')
    add_fig(s, 'Le MLRM pose que le leadership durable', 'mlrm-fig1-fr.png', 'Diagramme : la légitimité institutionnelle, l’alignement sur une raison d’être et la résilience psychologique se rejoignent dans un leadership durable', 'Le leadership durable naît à l’intersection des trois dimensions.', 1200, 640)
    add_fig(s, 'L’un des principaux apports', 'mlrm-fig2-fr.png', 'Triangle de l’échec du leadership : le Bureaucrate, le Risque d’épuisement et le Survivant isolé', 'Le triangle de l’échec : trois archétypes, selon le pilier qui manque.', 1200, 620)
    toc = toc_from(s, 'h2')
    se = BeautifulSoup(open(f'{S}/en/mlrm.html', encoding='utf-8').read(), 'html.parser')
    add_fig(se, 'The MLRM proposes that sustainable leadership', 'mlrm-fig1-en.png', 'Diagram: institutional legitimacy, purpose alignment and psychological resilience meet in sustainable leadership', 'Sustainable leadership emerges where the three dimensions meet.', 1200, 640)
    add_fig(se, 'A major analytical value', 'mlrm-fig2-en.png', 'The leadership failure triangle: the Bureaucrat, the Burnout Risk and the Isolated Survivor', 'The failure triangle: three archetypes, depending on which pillar is missing.', 1200, 620)
    toc_en = toc_from(se, 'h2', 'e')
    return dict(
        author='Rivo Ratsimanetrimanana',
        role_en='Advisor, 3R Geoeconomic Architects. Regional manager, real assets', role_fr='Conseiller, 3R Geoeconomic Architects. Responsable régional, actifs réels',
        title_en='Navigating complexity: the Malagasy Leadership Resilience Model',
        sub_en='A framework for purpose-driven leadership, institutional legitimacy and human flourishing in Madagascar',
        quote_en='Sustainable development is ultimately constrained not by resources but by the quality of leadership systems capable of mobilising those resources.',
        body_en=str(se), toc_en=toc_en,
        slug='modele-malgache-resilience-leadership',
        title='Naviguer dans la complexité : le Modèle malgache de résilience du leadership',
        sub='Un cadre pour un leadership guidé par le sens, la légitimité institutionnelle et l’épanouissement humain à Madagascar',
        kicker_fr='Texte conceptuel, leadership', kicker_en='Conceptual paper on leadership',
        quote='Le développement durable est limité, en définitive, non par les ressources, mais par la qualité des systèmes de leadership capables de les mobiliser.',
        sum_en='Why do some leaders last for decades while others collapse under pressure? A model built on three pillars, institutional legitimacy, purpose and psychological resilience, and the three failure patterns that appear when one is missing.',
        sum_fr='Pourquoi certains dirigeants tiennent-ils des décennies quand d’autres s’effondrent sous la pression ? Un modèle fondé sur trois piliers, légitimité institutionnelle, raison d’être et résilience psychologique, et les trois schémas d’échec qui apparaissent quand l’un manque.',
        body=str(s), toc=toc, image='mlrm-hero.png', date='2026-06-08')


from PIL import Image as _Img
def _dims(f):
    im = _Img.open('/home/user/3r-website/assets/img/blog/' + f); return im.size

ROVA = dict(author='Rova Ratsimanetrimanana', role_en='Executive Director, 3R Geoeconomic Architects', role_fr='Directeur exécutif, 3R Geoeconomic Architects')

def build_rr(key, slug, figs_fr, figs_en, meta):
    s = BeautifulSoup(open(f'{S}/{key}-fr.html', encoding='utf-8').read(), 'html.parser')
    for anchor, f, alt, cap in figs_fr:
        w, h = _dims(f); add_fig(s, anchor, f, alt, cap, w, h)
    toc = toc_from(s, 'h2')
    se = BeautifulSoup(open(f'{S}/en/{key}.html', encoding='utf-8').read(), 'html.parser')
    for anchor, f, alt, cap in figs_en:
        w, h = _dims(f); add_fig(se, anchor, f, alt, cap, w, h)
    toc_en = toc_from(se, 'h2', 'e')
    d = dict(ROVA); d.update(meta)
    d.update(body=str(s), toc=toc, body_en=str(se), toc_en=toc_en, slug=slug, image=f'{key}-hero.png')
    return d

def build_statecraft():
    return build_rr('statecraft', 'le-capital-comme-art-de-gouverner',
        [('Ce levier repose sur quatre ressorts', 'statecraft-fig2-fr.png', 'Capital, corridors, entreprise et gouvernance mènent à un partenariat durable', 'Quatre ressorts convertissent le levier en partenariat durable.'),
         ('L’architecture de ce basculement', 'statecraft-fig1-fr.png', 'Frise des années 1950 aux années 2020 : comment les États ont façonné le capital, et ce que le capital souverain est devenu', 'Du capital détenu par les États au capital déployé comme stratégie.')],
        [('Leverage rests on four levers', 'statecraft-fig2-en.png', 'Capital, corridors, enterprise and governance lead to durable partnership', 'Four levers convert leverage into durable partnership.'),
         ('The architecture behind this shift', 'statecraft-fig1-en.png', 'Timeline from the 1950s to the 2020s: how states shaped capital, and what sovereign capital became', 'From capital held by states to capital deployed as strategy.')],
        dict(title_en='Capital as statecraft', title='Le capital comme art de gouverner',
             sub_en='Sovereign wealth, economic diplomacy and the new architecture of capital',
             sub='Richesse souveraine, diplomatie économique et nouvelle architecture du capital',
             kicker_en='3R Reflections, June 2026', kicker_fr='Réflexions 3R, juin 2026',
             quote_en='In an age of sovereign capital, the decisive advantage is not ownership alone, but the discipline to earn productive rents.',
             quote='À l’ère du capital souverain, l’avantage décisif n’est pas la seule propriété, mais la discipline de gagner des rentes productives.',
             sum_en='How state capitalism, financialisation and sovereign wealth funds are redrawing the architecture of capital, from Temasek to the Gulf, Mauritius and Madagascar, and what it means for financiers.',
             sum_fr='Comment le capitalisme d’État, la financiarisation et les fonds souverains redessinent l’architecture du capital, de Temasek au Golfe, à Maurice et à Madagascar, et ce que cela change pour les financeurs.',
             date='2026-06-10'))

def build_borrowing():
    return build_rr('borrowing', 'au-dela-du-cout-de-l-emprunt',
        [('Il s’agit des taux de coupon', 'borrowing-fig1-fr.png', 'Coupons à l’émission : Trésor américain 4,3 %, Côte d’Ivoire 6,45 %, Bénin 8,4 %, Angola 9,5 %', 'Les États africains empruntent bien au-dessus de la référence américaine.'),
         ('Ce même capital procure', 'borrowing-fig3-fr.png', 'Les fonds propres produisent deux rendements : pour ceux qui les fournissent et pour la société', 'Une source de capital, deux rendements.'),
         ('L’Afrique abrite environ 18 %', 'borrowing-fig2-fr.png', 'Part de l’Afrique dans le monde : population 18 %, PIB 3 %, sociétés cotées 2,6 %, capitalisation 0,4 %', 'Des marchés trop petits pour la population d’un continent.'),
         ('La dette ne doit pas disparaître', 'borrowing-fig4-fr.png', 'Épargne, fonds propres, investissement, croissance et emplois, prospérité', 'Comment des fonds propres plus profonds financent la prospérité.')],
        [('These are coupon rates fixed', 'borrowing-fig1-en.png', 'Coupon rates at issue: US Treasury 4.3%, Côte d’Ivoire 6.45%, Benin 8.4%, Angola 9.5%', 'African sovereigns still borrow well above the US benchmark.'),
         ('That same capital earns', 'borrowing-fig3-en.png', 'Equity earns two returns: to its providers and to society', 'One source of capital, two returns.'),
         ('Africa is home to about 18%', 'borrowing-fig2-en.png', 'Africa’s share of the world: people 18%, output 3%, listed companies 2.6%, equity value 0.4%', 'Markets too small for a continent’s people.'),
         ('Debt should not disappear', 'borrowing-fig4-en.png', 'Savings, equity, investment, growth and jobs, prosperity', 'How a deeper equity base finances prosperity.')],
        dict(title_en='Beyond the cost of borrowing: the equity imperative', title='Au-delà du coût de l’emprunt : l’impératif des fonds propres',
             sub_en='Eight reflections on building stronger owners of capital in Africa and the Indian Ocean',
             sub='Huit réflexions pour bâtir des propriétaires du capital plus solides en Afrique et dans l’océan Indien',
             kicker_en='3R Reflections, June 2026', kicker_fr='Réflexions 3R, juin 2026',
             quote_en='The future of African finance depends less on finding new lenders than on building stronger owners of capital.',
             quote='L’avenir de la finance africaine dépend moins de nouveaux prêteurs que de propriétaires du capital plus solides.',
             sum_en='Why Africa’s capital debate must also become an equity debate: the cost of borrowing, a shallow equity base, and lessons from Singapore, the Gulf and Mauritius on turning savings into patient capital.',
             sum_fr='Pourquoi le débat africain sur le capital doit aussi porter sur les fonds propres : coût de l’emprunt, marchés trop étroits, et leçons de Singapour, du Golfe et de Maurice pour transformer l’épargne en capital patient.',
             date='2026-06-26'))

def build_kshaped():
    return build_rr('kshaped', 'refermer-l-economie-en-k',
        [('Dans le modèle des manuels', 'kshaped-fig1-fr.png', 'Canal direct des taux dans le modèle RANK, canal indirect du revenu dans le modèle HANK', 'Là où les ménages vivent au jour le jour, la politique passe par le revenu.'),
         ('Les transferts soutiennent', 'kshaped-fig2-fr.png', 'Profil illustratif : un transfert s’estompe, un actif productif avec des compétences produit des gains durables', 'Du soutien à l’accumulation.')],
        [('In the textbook model', 'kshaped-fig1-en.png', 'Direct rate channel in the RANK model, indirect income channel in the HANK model', 'Where households live hand to mouth, policy works through income.'),
         ('Transfers lift consumption', 'kshaped-fig2-en.png', 'Illustrative profile: a transfer fades, a productive asset with skills keeps paying', 'From relief to compounding.')],
        dict(title_en='Closing the K-shaped economy', title='Refermer l’économie en K',
             sub_en='The HANK imperative and convergence from below',
             sub='L’impératif HANK et la convergence par le bas',
             kicker_en='3R Reflections in brief, June 2026', kicker_fr='Réflexions 3R en bref, juin 2026',
             quote_en='The lesson is not to support consumption but to finance income-generating activity.',
             quote='La leçon n’est pas de soutenir la consommation, mais de financer l’activité génératrice de revenus.',
             sum_en='African growth is resolving into a K. Why monetary policy reaches the informal majority through income rather than interest rates, and why productive assets outlast transfers.',
             sum_fr='La croissance africaine prend la forme d’un K. Pourquoi la politique monétaire atteint la majorité informelle par le revenu plutôt que par les taux, et pourquoi les actifs productifs durent plus que les transferts.',
             date='2026-06-01'))

def build_mapping():
    return build_rr('mapping', 'cartographier-l-attractivite-de-l-afrique',
        [('Les travaux d’Aghion montrent', 'mapping-fig1-fr.png', 'U inversé : l’innovation culmine à un niveau intermédiaire de concurrence', 'Ni monopole ni concurrence acharnée : l’innovation culmine entre les deux.'),
         ('La matrice qui suit est indicative', 'mapping-fig2-fr.png', 'Matrice influence et implication, et les neuf groupes de parties prenantes', 'Le cadre d’engagement : un outil, pas un verdict.'),
         ('L’investissement direct étranger en Afrique a atteint', 'mapping-fig3-fr.png', 'IDE vers l’Afrique : 97 milliards de dollars en 2024, 59 milliards en 2025', 'Un record, puis un repli de 38 %.'),
         ('Fin mai 2026', 'mapping-fig4-fr.png', 'Patrimoine transfrontalier : Hong Kong 2,95, Suisse 2,94, Singapour 2,1, Maurice 0,74 milliers de milliards de dollars', 'Les places asiatiques dépassent la Suisse ; Maurice ancre la place de l’Afrique.')],
        [('Aghion’s research shows an inverted U', 'mapping-fig1-en.png', 'Inverted U: innovation peaks at a middle level of competition', 'Neither monopoly nor cut-throat competition: innovation peaks in between.'),
         ('The matrix that follows is illustrative', 'mapping-fig2-en.png', 'Influence and implication matrix, and the nine stakeholder groups', 'The engagement framework: a tool, not a verdict.'),
         ('Foreign direct investment to Africa surged', 'mapping-fig3-en.png', 'FDI to Africa: USD 97 billion in 2024, USD 59 billion in 2025', 'A record, then a 38% reversal.'),
         ('In late May 2026', 'mapping-fig4-en.png', 'Cross-border wealth: Hong Kong 2.95, Switzerland 2.94, Singapore 2.1, Mauritius 0.74 USD trillion', 'The Asian hubs overtake Switzerland; Mauritius anchors Africa’s foothold.')],
        dict(title_en='Mapping Africa’s economic attractiveness', title='Cartographier l’attractivité économique de l’Afrique',
             sub_en='Innovation, convergence and the stakeholder imperative: seven reflections from a K-shaped economy',
             sub='Innovation, convergence et impératif des parties prenantes : sept réflexions sur une économie en K',
             kicker_en='3R Reflections, June 2026', kicker_fr='Réflexions 3R, juin 2026',
             quote_en='Stakeholder mapping is the diagnosis. Stakeholder engagement is the cure.',
             quote='La cartographie des parties prenantes est le diagnostic. Leur engagement est le remède.',
             sum_en='Seven reflections on lifting the lower branch of the K: innovation through competition, a stakeholder map, the FDI record and reversal, the Asian Tigers and the spark of African SMEs.',
             sum_fr='Sept réflexions pour relever la branche inférieure du K : l’innovation par la concurrence, la carte des parties prenantes, le record puis le repli des IDE, les Tigres asiatiques et l’étincelle des PME africaines.',
             date='2026-05-30'))


# ---------------------------------------------------------------- page

HEAD = open(f'{S}/page_head.html', encoding='utf-8').read()
FOOT = open(f'{S}/page_foot.html', encoding='utf-8').read()


def page(a, others):
    e = html.escape
    toc_html = ''
    if a['toc']:
        lis = ''.join(f'<li><a href="#{i}">{nbsp_fr(e(t))}</a></li>' for i, t in a['toc'])
        lis_en = ''.join(f'<li><a href="#{i}">{e(t)}</a></li>' for i, t in a['toc_en'])
        toc_html = (f'<nav class="blog-toc" data-l="fr" lang="fr" aria-label="Sommaire"><small>Sommaire</small><ol>{lis}</ol></nav>'
                    f'<nav class="blog-toc" data-l="en" lang="en" aria-label="Contents"><small>Contents</small><ol>{lis_en}</ol></nav>')
    img = ''
    if a['image']:
        img = (f'<img class="art-hero__img art-hero__img--cut" src="../assets/img/blog/{a["image"]}" alt="" width="900" height="1671">' if a['image']=='madagascar-2060-map.png'
               else f'<img class="art-hero__img" src="../assets/img/blog/{a["image"]}" alt="" width="600" height="800">')
    more = ''.join(
        f'<a class="pub" href="{o["slug"]}.html"><span class="pub__img"><img src="../assets/img/blog/thumbs/{o["slug"]}.jpg" alt="" loading="lazy" width="720" height="405"></span><div class="meta"><span data-l="en">{e(o["kicker_en"])}</span><span data-l="fr">{e(o["kicker_fr"])}</span></div><h4 data-l="en">{e(o["title_en"])}</h4><h4 data-l="fr" lang="fr">{e(o["title"])}</h4><p data-l="en">{e(o["sum_en"])}</p><p data-l="fr">{e(o["sum_fr"])}</p><span class="link"><span data-l="en">Read</span><span data-l="fr">Lire</span></span></a>'
        for o in others)
    AUTHOR = a.get('author', globals()['AUTHOR'])
    if not a.get('role_en') and AUTHOR == globals()['AUTHOR']:
        a = dict(a, role_en='Senior Advisor, 3R Geoeconomic Architects', role_fr='Conseiller principal, 3R Geoeconomic Architects')
    role = (f'<span data-l="en">{e(a["role_en"])}</span><span data-l="fr">{e(a["role_fr"])}</span>') if a.get('role_en') else ''
    title_en = f'{a["title_en"]}, by {AUTHOR}, 3R Geoeconomic Architects'
    title_fr = f'{a["title"]}, par {AUTHOR}, 3R Geoeconomic Architects'
    og = f'https://3rmaison.com/assets/img/blog/{a["image"]}' if a['image'] else 'https://3rmaison.com/assets/img/perspectives-banner.jpg'
    head = (HEAD.replace('{{TITLE_EN}}', e(title_en)).replace('{{TITLE_FR}}', e(title_fr))
            .replace('{{DESC_EN}}', e(a['sum_en'])).replace('{{DESC_FR}}', e(a['sum_fr']))
            .replace('{{OG_TITLE}}', e(a['title'])).replace('{{OG_IMAGE}}', og))
    body = nbsp_fr(a['body'])
    hero_cls = 'art-hero art-hero--blog' + (' has-img' if a['image'] else '')
    return f'''{head}
<main id="main">
<section class="{hero_cls}">
  <div class="wrap">
    <div class="art-hero__text">
      <div class="crumbs"><a href="../index.html#insights"><span data-l="en">← Thought leadership</span><span data-l="fr">← Publications</span></a></div>
      <div class="meta"><span data-l="en">{e(a['kicker_en'])}</span><span data-l="fr">{e(a['kicker_fr'])}</span></div>
      <h1 data-l="en">{e(a['title_en'])}</h1><h1 data-l="fr" lang="fr">{e(a['title'])}</h1>
      <p class="sub" data-l="en">{e(a['sub_en'])}</p><p class="sub" data-l="fr" lang="fr">{e(a['sub'])}</p>
      <p class="byline">{AUTHOR}</p>
    </div>
    {img}
  </div>
</section>

<section class="art-sec art-sec--blog">
  <div class="art">
    <blockquote class="blog-epigraph" data-l="en"><p>{e(a['quote_en'])}</p></blockquote>
    <blockquote class="blog-epigraph" data-l="fr" lang="fr"><p>{nbsp_fr(e(a['quote']))}</p></blockquote>
    {toc_html}
    <article class="blog" data-l="en" lang="en">
{a['body_en']}
    </article>
    <article class="blog" data-l="fr" lang="fr">
{body}
    </article>
    <div class="sig blog-sig">
      <b>{AUTHOR}</b>{role}
    </div>
  </div>
</section>

<section class="sec sec--paper">
  <div class="wrap">
    <div class="pubs-head" style="margin-top:0"><h3><span data-l="en">More essays</span><span data-l="fr">Autres essais</span></h3></div>
    <div class="pubs pubs--two">{more}</div>
  </div>
</section>
</main>
{FOOT}'''


def main():
    arts = [build_2060(), build_leadership(), build_borrowing(), build_statecraft(), build_kshaped(), build_mapping(), build_mlrm(), build_silence(), build_debout(), build_collectif()]
    import os, json
    os.makedirs(OUT, exist_ok=True)
    for a in arts:
        au = lambda o: o.get('author', AUTHOR)
        others = [o for o in arts if o is not a and au(o) == au(a)] + [o for o in arts if o is not a and au(o) != au(a)]
        others = others[:4]
        open(f'{OUT}/{a["slug"]}.html', 'w', encoding='utf-8').write(page(a, others))
    json.dump([{k: a[k] for k in ('slug', 'title', 'title_en', 'sub', 'sub_en', 'kicker_en', 'kicker_fr', 'sum_en', 'sum_fr', 'image', 'date')} for a in arts],
              open(f'{S}/articles.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('built', [a['slug'] for a in arts])


if __name__ == '__main__':
    main()
