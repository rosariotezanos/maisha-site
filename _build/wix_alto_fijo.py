#!/usr/bin/env python3
"""Códigos para Wix (editor Harmony): todas las páginas con la MISMA altura.

- Sin menú, sin pie de página y sin botones de navegación.
- El contenido se reparte entre páginas para que todas midan parecido.
- La altura queda fija por tamaño de pantalla (computador / tablet / celular);
  el espacio que sobra lo absorbe un bloque de cierre al final de cada página.
Salida: site/wix-alto-fijo/index.html
Uso: python3 _build/wix_alto_fijo.py [--medir]
"""
import html, os, re, sys
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wix_codigo as W
import wix_sin_botones as SB

OUT = os.path.join(W.SITE, 'wix-alto-fijo')
MEASURE = '--medir' in sys.argv

# Altura única por tamaño de pantalla (px). Breakpoints de Wix: ≥1001 / 751–1000 / ≤750
H = {'desktop': 4450, 'tablet': 6350, 'mobile': 7300}

SRC = {}


WIX = 'https://rosariotezanos.wixsite.com/my-site-9'
ANCHOR_PAGE = {'historia': 'historia', 'equipo': 'equipo', 'medios': 'equipo'}


def wix_url(page, anchor):
    a = (anchor or '').lstrip('#')
    if page == 'nosotros' and a in ANCHOR_PAGE:
        page = ANCHOR_PAGE[a]
    if page == 'index':
        return WIX
    return f'{WIX}/{page}'


def with_buttons(doc):
    soup = BeautifulSoup(doc, 'html.parser')
    for a in soup.find_all('a', href=True):
        h = a['href']
        m = re.match(r'^([\w-]+)\.html(#[\w-]*)?$', h)
        if m:
            a['href'] = wix_url(m.group(1), m.group(2)); a['data-wix'] = '1'
            if m.group(2) and len(m.group(2)) > 1: a['data-anchor'] = m.group(2)[1:]
            a.attrs.pop('target', None)
        elif h.startswith('#'):
            # anclas dentro de la misma página: no hacen nada en un recuadro de altura completa
            a.attrs.pop('href', None)
    for el in soup.select('.help a'):   # "Call now" apuntaba al pie de página
        el.decompose()
    for el in soup.select('.crumbs, .subnav'):
        el.decompose()
    return str(soup)


def src(name):
    if name not in SRC:
        SRC[name] = BeautifulSoup(with_buttons(W.page_code(name, chrome=True)), 'html.parser')
    return SRC[name]


def sec(name, i):
    main = src(name).find('main')
    return str([c for c in main.children if getattr(c, 'name', None)][i])


def hero(eyebrow, title, lead, img, hand, variant=''):
    return f'''<section class="phero {variant}"><div class="wrap phero-grid">
  <div><p class="eyebrow" style="margin-bottom:14px">{eyebrow}</p><h1 class="h1">{title}</h1><p class="lead">{lead}</p></div>
  <figure class="phero-photo"><img src="{W.BASE}img/{img}.jpg" alt=""><span class="hand">{hand}</span></figure>
</div></section>'''


def quote(text, who, role, img=None):
    if not img:
        return f'''<section class="sec"><div class="wrap qsolo"><blockquote><p>{html.escape(text)}</p><cite><strong>{html.escape(who)}</strong>{html.escape(role)}</cite></blockquote></div></section>'''
    return f'''<section class="sec"><div class="wrap quote">
  <img src="{W.BASE}img/{img}.jpg" alt="{html.escape(who)}" loading="lazy">
  <blockquote><p>{html.escape(text)}</p><cite><strong>{html.escape(who)}</strong>{html.escape(role)}</cite></blockquote>
</div></section>'''


def gallery_first(name, i, n):
    h = BeautifulSoup(sec(name, i), 'html.parser')
    for img in h.select('.gallery img')[n:]:
        img.decompose()
    return str(h)


SOCIO = '''<section class="sec" style="padding-top:20px"><div class="wrap"><div class="socio">
  <div class="socio-text">
    <p class="eyebrow">Hazte socio</p>
    <h2 class="h2">Un aporte mensual, <em>todo el año</em></h2>
    <p class="lead">Los socios nos permiten planificar y acompañar a cada madre de principio a fin. Elige un monto y escríbenos para inscribirte.</p>
    <div class="socio-mail"><span>Inscríbete en</span><b>donaciones@fundacionmaisha.com</b><button class="copy" type="button" data-copy="donaciones@fundacionmaisha.com">Copiar</button></div>
    <p class="socio-note">¿Desde el extranjero? También puedes aportar por PayPal.</p>
  </div>
  <ul class="socio-tiers">
    <li><span class="st-k">Al mes</span><b>$10.000</b><p>Una ecografía: ver al bebé por primera vez.</p></li>
    <li class="st-hi"><span class="st-tag">Más elegido</span><span class="st-k">Al mes</span><b>$25.000</b><p>Un control prenatal: un embarazo acompañado, mes a mes.</p></li>
    <li><span class="st-k">Al mes</span><b>$100.000</b><p>Insumos y alimentación para una madre en acogida.</p></li>
  </ul>
</div></div></section>'''

DDHH = '''<section class="sec" style="padding-top:20px"><div class="wrap">
  <div class="vsteps-panel">
    <div class="vs-head"><p class="eyebrow">El proyecto 2025</p><h2 class="h2">Derechos Humanos y Ciudadanía, <em>paso a paso</em></h2></div>
    <ol class="vsteps">
      <li><span class="vs-n">01</span><span class="vs-date">Mayo 2025</span><h3>Inicio</h3><p>Comenzamos el proyecto gracias al fondo PAEE de la Embajada de Chile en Kenia.</p></li>
      <li><span class="vs-n">02</span><span class="vs-date">2025</span><h3>Formación</h3><p>278 jóvenes de los slums de Nairobi se formaron en Derechos Humanos y Educación Cívica junto a la Escuela de Derecho de la Universidad de Strathmore.</p></li>
      <li><span class="vs-n">03</span><span class="vs-date">Octubre 2025</span><h3>Graduación</h3><p>El ciclo cerró con una ceremonia de graduación en la Strathmore Law Clinic.</p><span class="vs-hand">¡Hongera!</span></li>
    </ol>
  </div>
</div></section>'''

CIERRE = '''<section class="cierre"><div class="kanga" aria-hidden="true"></div><div class="wrap cierre-in">
  <span class="cierre-mark" aria-hidden="true"></span>
  <p class="cierre-t">Maisha significa <b>vida</b></p>
  <p class="cierre-s">Fundación chilena que acompaña a mujeres embarazadas, madres y jóvenes en Kibera, Nairobi.</p>
  <p class="cierre-c">contacto@fundacionmaisha.com · Santiago, Chile · Nairobi, Kenia</p>
</div></section>'''

PAGES = {
    'index': ('Inicio', '(página de inicio)', lambda: [sec('index', i) for i in (0, 1, 2, 3, 6)]),
    'nosotros': ('Nosotros', 'nosotros', lambda: [sec('nosotros', 0), sec('nosotros', 1), sec('nosotros', 4), sec('nosotros', 6), sec('index', 7)]),
    'historia': ('Historia', 'historia', lambda: [
        hero('Nuestra historia', 'Maisha nació en el corazón de <em>Kibera</em>',
             'Desde 2009, cuando Mama Domitila empezó a acompañar a mujeres embarazadas en su población, hasta hoy.',
             'historia-2009', 'Desde 2009', 'ph-wide'),
        sec('nosotros', 2), sec('index', 4)]),
    'equipo': ('Equipo', 'equipo', lambda: [
        hero('Equipo', 'Las personas detrás de <em>Maisha</em>',
             'Un equipo entre Chile y Kenia: directorio, coordinación en terreno y asesores de cada programa.',
             'historia-equipo', 'Chile ♥ Kenia', 'ph-rev'),
        sec('nosotros', 5), sec('nosotros', 3)]),
    'voluntariado': ('Voluntariado', 'voluntariado', lambda: [sec('voluntariado', i) for i in range(3)] + [sec('voluntariado', 4)] + [
        quote('Nosotros no le vamos a cambiar el mundo a nadie; las únicas que pueden hacerlo son ellas. Pero sí creo profundamente que podemos empoderarlas, apoyarlas, entregarles cariño, risas y ser parte de su red, de su familia extendida.',
              'Antonia Robert', 'Voluntaria Maisha · Memoria 2025', 'testimonios/antonia-robert'), sec('voluntariado', 5)]),
    'dona': ('Dona', 'dona', lambda: [sec('dona', 0), SOCIO, sec('dona', 1), sec('index', 3),
                                      quote('Gracias por encargarse de mis gastos del hospital. Tuve una cesárea y agradecí mucho que me ayudaran con todos los gastos. ¡Gracias a Dios estoy viva!',
                                            'Mitchel Auma', 'Madre Maisha, mamá de Velt · Memoria 2025', 'testimonios/mitchel-auma')]),
    'programa-acogida': ('Acogida', 'programa-acogida', lambda: [sec('programa-acogida', i) for i in range(4)] + [gallery_first('programa-acogida', 4, 3), sec('programa-acogida', 5)]),
    'programa-salud': ('Salud', 'programa-salud', lambda: [sec('programa-salud', i) for i in range(6)]),
    'programa-educacion': ('Educación Sexual', 'programa-educacion', lambda: [sec('programa-educacion', i) for i in (0, 1, 2, 3, 4, 6)]),
    'programa-sustentabilidad': ('Sustentabilidad', 'programa-sustentabilidad', lambda: [sec('programa-sustentabilidad', i) for i in range(6)]),
    'programa-derechos': ('Derechos Humanos', 'programa-derechos', lambda: [sec('programa-derechos', i) for i in (0, 1, 3, 4)]),
}

# Reparte el espacio sobrante entre las secciones (en vez de dejarlo todo al final)
NAV_JS = '''<script>window.MAISHA_INFRAME=true;document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[data-wix]');if(!a)return;e.preventDefault();e.stopPropagation();try{window.top.location.href=a.href;}catch(err){window.open(a.href,'_blank','noopener');}},true);</script>'''

FIT_JS = '''<script>(function(){
  var m=document.querySelector('main.fijo'); if(!m) return;
  var secs=[].slice.call(m.children);
  var base=secs.map(function(s){return parseFloat(getComputedStyle(s).paddingBottom)||0;});
  function fit(){
    secs.forEach(function(s,i){s.style.paddingBottom=base[i]+'px';});
    var fills=[].slice.call(v.querySelectorAll(':scope > .relleno'));
    fills.forEach(function(f){f.hidden=true;});
    var natural=0;
    secs.forEach(function(s){natural+=s.offsetHeight;});
    var extra=m.clientHeight-natural;
    fills.sort(function(a,b){return (+a.dataset.o)-(+b.dataset.o);}).forEach(function(f){
      if(extra<160) return; f.hidden=false; var h=f.offsetHeight; if(h<=extra-40){extra-=h;}else{f.hidden=true;}
    });
    if(extra>0){var per=Math.floor(extra/secs.length);secs.forEach(function(s,i){s.style.paddingBottom=(base[i]+per)+'px';});}
    // seguridad: si algo quedó más alto de lo medido, se sacan rellenos hasta que quepa
    var shown=fills.filter(function(f){return !f.hidden;});
    while(m.scrollHeight>m.clientHeight+1){
      secs.forEach(function(s,i){s.style.paddingBottom=base[i]+'px';});
      if(!shown.length) break; shown.pop().hidden=true;
    }
  }
  fit(); window.addEventListener('load',fit); window.addEventListener('resize',fit);
  if(window.ResizeObserver){var t,ro=new ResizeObserver(function(){clearTimeout(t);t=setTimeout(fit,60);});ro.observe(document.body);secs.forEach(function(s){ro.observe(s.firstElementChild||s);});}
  [].forEach.call(m.querySelectorAll('img'),function(i){if(!i.complete)i.addEventListener('load',function(){setTimeout(fit,30);});});
})();</script>'''

FIX_CSS = '''
html,body{margin:0;background:#fff}
main.fijo{display:flex;flex-direction:column;overflow:hidden}
main.fijo > section{flex:0 0 auto}
main.fijo > .cierre{flex:1 1 auto;min-height:230px;display:flex;flex-direction:column;background:var(--sand)}
.cierre-in{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding-block:28px;text-align:center}
.cierre-in p{margin:0}
.cierre-t{font:600 1.35rem var(--display);color:var(--ink)}
.cierre-s{max-width:46ch;color:var(--muted);font-size:1rem}
.cierre-c{font-size:.9rem;color:var(--muted);letter-spacing:.02em}
@media (min-width:601px){main.fijo .ways{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:750px){
 main.fijo .values{grid-template-columns:1fr 1fr;gap:12px}
 main.fijo .value{padding:18px 16px 20px}
 main.fijo .value p{font-size:.88rem}
 main.fijo .what{grid-template-columns:1fr 1fr;gap:12px}
 main.fijo .what div{padding:12px 14px 16px}
 main.fijo .what b{font-size:1.2rem}
 main.fijo .what p{font-size:.85rem}
 main.fijo .qa{padding:20px 18px 22px}
 main.fijo .qa p{font-size:.92rem}
 main.fijo .kib-photos{display:none}
 main.fijo .extra img{display:none}
}
.cierre-in b{color:var(--orange-ink);font-weight:600}
.cierre-mark{display:block;width:150px;aspect-ratio:628/88;background:var(--orange);-webkit-mask:url(__BASE__img/logo-maisha.png) center/contain no-repeat;mask:url(__BASE__img/logo-maisha.png) center/contain no-repeat}
@media (min-width:1001px){main.fijo .prog-grid{grid-template-columns:repeat(5,minmax(0,1fr))}main.fijo .prog p{display:block}}
main.fijo .tl img{max-width:440px;justify-self:center}
.qsolo{max-width:900px}
.qsolo blockquote{margin:0;text-align:center}
.qsolo blockquote p{font:600 clamp(1.25rem,2.1vw,1.65rem)/1.4 var(--display);text-wrap:pretty}
.qsolo blockquote p::before{content:"“";display:block;font:700 4rem/0.7 var(--display);color:var(--orange);margin-bottom:12px}
.qsolo cite{display:block;margin-top:18px;font-style:normal;color:var(--muted)}
.qsolo cite strong{display:block;color:var(--ink)}
/* Sección final antes del cierre: sin margen extra */

'''


def heights_css():
    if MEASURE:
        return ''
    return ('body{display:flex;flex-direction:column}body>main.fijo{flex:1 1 auto;min-height:0}body>footer.site{flex:0 0 auto}'
            f'@media (min-width:1001px){{body{{height:{H["desktop"]}px}}}}'
            f'@media (min-width:751px) and (max-width:1000px){{body{{height:{H["tablet"]}px}}}}'
            f'@media (max-width:750px){{body{{height:{H["mobile"]}px}}}}')


def build_page(name):
    label, url, parts = PAGES[name]
    # base: documento del Inicio (trae todo el CSS del sitio); se suman los <style> de todas las páginas
    base = BeautifulSoup(with_buttons(W.page_code('index', chrome=True)), 'html.parser')
    styles, seen = [], set()
    for n in ['index', 'nosotros', 'voluntariado', 'dona', 'programa-acogida', 'programa-educacion']:
        for st in src(n).find_all('style'):
            t = st.string or ''
            if t and t not in seen:
                seen.add(t); styles.append(t)
    for st in base.find_all('style'):
        st.decompose()
    main = base.find('main')
    main.clear()
    main['class'] = 'fijo'
    main.append(BeautifulSoup('\n'.join(parts()), 'html.parser'))
    css = '\n'.join(styles) + FIX_CSS.replace('__BASE__', W.BASE) + heights_css()
    head_style = base.new_tag('style'); head_style.string = css
    (base.find('head') or base).append(head_style)
    base.find('body').append(BeautifulSoup(NAV_JS + (FIT_JS if not MEASURE else ''), 'html.parser'))
    title = base.find('title')
    if title: title.string = f'{label} · Fundación Maisha'
    out = str(base)
    from PIL import Image
    def dims(mm):
        rel = mm.group(1)
        try:
            with Image.open(os.path.join(W.ROOT, rel)) as im: w, h = im.size
        except Exception:
            return mm.group(0)
        return f'<img src="{W.BASE}{rel}" width="{w}" height="{h}"'
    out = re.sub(r'<img src="' + re.escape(W.BASE) + r'(img/[^"]+)"(?![^>]*\bwidth=)', dims, out)
    return out


def build():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for name, (label, url, _) in PAGES.items():
        code = build_page(name)
        if MEASURE:
            open(os.path.join(OUT, f'_m_{name}.html'), 'w', encoding='utf-8').write(code)
        items.append(f'''<section class="it">
  <div class="top"><div><h2>{html.escape(label)}</h2><p>URL de la página en Wix: <code>{html.escape(url)}</code> · {len(code)//1024} KB</p></div>
  <button type="button" data-i="{name}">Copiar código</button></div>
  <textarea id="c-{name}" readonly spellcheck="false">{html.escape(code)}</textarea>
</section>''')
    tpl = open(os.path.join(W.OUT, 'index.html'), encoding='utf-8').read()
    page = (tpl[:tpl.index('<h1>')] + '<h1>Código para Wix · misma altura, con menú, pie de página y botones</h1>'
            f'<p class="lead">Con menú, pie de página y botones que llevan a tus páginas de Wix. Altura del elemento y de la sección en <b>todas</b> las páginas: '
            f'<b>{H["desktop"]:,} px</b> en computador, <b>{H["tablet"]:,} px</b> en tablet y <b>{H["mobile"]:,} px</b> en celular.</p>'.replace(',', '.')
            + ''.join(items) + tpl[tpl.index('</main><script>'):])
    if not MEASURE:
        open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)


if __name__ == '__main__':
    build(); print('ok')


# ---------------------------------------------------------------- RELLENOS (contenido de la Memoria 2025)
from icons import icon as _icon
FR_QUOTES = [
  ("Creemos que vamos a hacer algo por ellas, pero finalmente ellas hacen mucho más por nosotros.", "Magdalena Soto", "Voluntaria Maisha"),
  ("Aprendí a tejer y tejí gorritos para mi hija. Planeo volver al colegio el año que viene. ¡Seguiré en contacto!", "Barbara Atero", "Madre Maisha"),
  ("Maisha, Vida. Una palabra tan potente en sí misma, pero que cobra aún más significado cuando uno la enfrenta en un contexto de extrema dificultad.", "Verónica Córdova", "Coordinadora de Operaciones en Kenia"),
  ("Aprendí a convivir con otras personas. Eso fue muy importante. También me encantó cómo Domtila nos cuidó.", "Cynthia Nabwire", "Madre Maisha"),
  ("Trabajar con las mamás Maisha fue un regalo inmenso: acompañarlas, escuchar sus historias y ver su resiliencia.", "Margarita Pollock", "Voluntaria de Salud y Educación"),
  ("Puedo enseñar a otras personas lo que aprendí en las charlas de salud sobre cómo cuidar a sus hijos.", "Blessings Achebe", "Madre Maisha"),
  ("Nuestro trabajo de acompañamiento va mucho más allá de facilitar actividades: es escuchar con respeto y estar presente.", "Raquel Montero", "Voluntaria de Acogida"),
  ("Estos meses me enseñaron a apreciar lo que tengo, a valorar la vida y a amar sin condiciones.", "Francisca Palma", "Voluntaria Maisha"),
]
FR_STATS = [
  ("12.000", "Toallas reutilizables", "entregadas en 2025 a niñas y jóvenes con Menstruación Sin Reglas.", "toalla"),
  ("4.000", "Jóvenes", "y 100 educadores formados en educación sexual y afectiva durante 2025.", "grupo"),
  ("50", "Mujeres", "capacitadas en costura y finanzas en Nairobi gracias al Fondo Chile.", "hilo"),
  ("2025", "IF Social Impact Prize", "ganado con EmpowerHER, nuestro proyecto de empoderamiento económico.", "bandera"),
  ("278", "Jóvenes", "formados en Derechos Humanos junto a la Universidad de Strathmore.", "birrete"),
]
FR_PHOTOS = [("acogida-1", "salud-2", "educacion-4"), ("comunidad", "voluntariado-4", "kibera"),
             ("salud-equipo", "educacion-5", "acogida-4"), ("derechos-grupo", "sustentabilidad-4", "historia-2019")]
FR_KANGA = [("Karibu", "Bienvenida a la familia Maisha"), ("Asante sana", "Gracias por acompañarnos"), ("Maisha", "significa vida")]


def filler_block(kind, n):
    if kind == 'q':
        t, w, r = FR_QUOTES[n % len(FR_QUOTES)]
        return f'<div class="wrap rq"><blockquote><p>{html.escape(t)}</p><cite><strong>{html.escape(w)}</strong>{html.escape(r)} · Memoria 2025</cite></blockquote></div>'
    if kind == 's':
        num, lab, d, ic = FR_STATS[n % len(FR_STATS)]
        return f'<div class="wrap"><div class="rs">{_icon(ic, "ico rs-ico")}<b>{num}</b><div><strong>{html.escape(lab)}</strong><p>{html.escape(d)}</p></div></div></div>'
    if kind == 'p':
        imgs = FR_PHOTOS[n % len(FR_PHOTOS)]
        return '<div class="wrap rp">' + ''.join(f'<img src="{W.BASE}img/{i}.jpg" alt="" loading="lazy">' for i in imgs) + '</div>'
    k, sub = FR_KANGA[n % len(FR_KANGA)]
    return f'<div class="rk"><div class="kanga" aria-hidden="true"></div><div class="wrap rk-in"><span class="hand">{k}</span><p>{html.escape(sub)}</p></div><div class="kanga" aria-hidden="true"></div></div>'


# los programas ya muestran sus propias cifras: no repetir cifras sueltas ahí
STATS_FOR = {k: [] for k in ('programa-acogida', 'programa-salud', 'programa-educacion', 'programa-sustentabilidad', 'programa-derechos')}


def add_fillers(view_html, page_index, name=''):
    soup = BeautifulSoup(view_html, 'html.parser')
    for g in soup.select('.gallery'):              # sin una foto sola en la última fila
        imgs = g.find_all('img')
        if len(imgs) > 3 and len(imgs) % 3 == 1:
            imgs[-1].decompose()
    secs = [c for c in soup.children if getattr(c, 'name', None) == 'section']
    has_gallery = bool(soup.select_one('.gallery'))
    stats_pool = STATS_FOR.get(name, list(range(len(FR_STATS))))
    used = {'q': set(), 's': set(), 'p': set(), 'k': set()}
    def pick(kind, start):
        pool = stats_pool if kind == 's' else list(range({'q': len(FR_QUOTES), 'p': len(FR_PHOTOS), 'k': len(FR_KANGA)}[kind]))
        free = [x for x in pool if x not in used[kind]]
        if not free: return None
        x = free[start % len(free)]; used[kind].add(x); return x
    order = ['q', 's', 'p', 'k'] if not has_gallery else ['q', 's', 'k']
    for j, sct in enumerate(secs):
        cls = ' '.join(sct.get('class') or [])
        if 'hero' in cls or sct.has_attr('hidden'):
            continue
        o = abs(j - len(secs) // 2)
        blocks = []
        for slot in range(2):
            for t in range(len(order)):
                kind = order[(page_index + j + slot * 2 + t) % len(order)]
                if blocks and (kind == blocks[-1][0] or kind == 'k'):
                    continue                      # nunca dos del mismo tipo seguidos ni dos franjas
                x = pick(kind, page_index + j)
                if x is not None:
                    blocks.append((kind, x)); break
        html_parts = ''.join(f'<div class="relleno" hidden data-o="{o + 10 * k}">{filler_block(kind, x)}</div>' for k, (kind, x) in enumerate(blocks))
        if html_parts:
            sct.insert_after(BeautifulSoup(html_parts, 'html.parser'))
    return str(soup)


FILL_CSS = """
.relleno{padding-block:8px 48px}
.rq{max-width:860px}
.rq blockquote{margin:0;text-align:center}
.rq p{font:500 clamp(1.15rem,1.9vw,1.45rem)/1.45 var(--display);color:var(--ink);text-wrap:pretty}
.rq p::before{content:"“";display:block;font:700 3.4rem/.7 var(--display);color:var(--orange);margin-bottom:10px}
.rq cite{display:block;margin-top:14px;font-style:normal;font-size:.92rem;color:var(--muted)}
.rq cite strong{display:block;color:var(--ink)}
.rs{display:flex;align-items:center;gap:22px;flex-wrap:wrap;background:linear-gradient(135deg,var(--orange-soft),var(--sand) 60%);border-radius:var(--r);padding:26px 30px}
.rs b{font:700 clamp(2.4rem,4.5vw,3.4rem)/1 var(--display);color:var(--ink);font-variant-numeric:tabular-nums}
.rs strong{display:block;font:600 .8rem var(--display);letter-spacing:.12em;text-transform:uppercase;color:var(--orange-ink)}
.rs p{margin:4px 0 0;color:var(--muted);max-width:52ch}
.rs-ico{width:40px;height:40px;padding:12px;box-sizing:content-box;border-radius:50%;background:#fff;color:#3E4659;flex:none}
.rp{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}
.rp img{width:100%;height:clamp(110px,16vw,240px);object-fit:cover;object-position:50% 30%;border-radius:18px}
.rk{background:var(--sand)}
.rk-in{display:flex;align-items:center;justify-content:center;gap:16px;flex-wrap:wrap;padding-block:30px;text-align:center}
.rk-in .hand{font-size:2.2rem}
.rk-in p{margin:0;font:500 1.1rem var(--display);color:var(--muted)}
@media (max-width:750px){.rp{gap:8px}.rp img{border-radius:12px}.rs{padding:20px}.relleno{padding-block:4px 36px}}
.menu.nav-lock .drop{opacity:0!important;visibility:hidden!important;pointer-events:none}
"""

# ---------------------------------------------------------------- UN SOLO CÓDIGO (todas las páginas adentro)
SPA_OUT = os.path.join(W.SITE, 'wix-un-codigo')
SPA_PAGES = list(PAGES.keys())
STORE_URL = WIX + '/category/all-products'   # página de la tienda (Wix Stores)
ANCHOR_VIEW = {'historia': 'historia', 'equipo': 'equipo', 'medios': 'equipo'}

SPA_JS = '''<script>(function(){
  var views=[].slice.call(document.querySelectorAll('main.fijo > .view'));
  var topA=document.getElementById('maisha-top');
  if(!topA){topA=document.createElement('div');topA.id='maisha-top';topA.tabIndex=-1;topA.setAttribute('aria-hidden','true');topA.style.cssText='position:absolute;top:0;left:0;width:1px;height:1px;outline:none;scroll-margin-top:72px;';document.body.insertBefore(topA,document.body.firstChild);}
  function toTop(){
    try{window.scrollTo(0,0);document.documentElement.scrollTop=0;document.body.scrollTop=0;}catch(err){}
    try{topA.scrollIntoView({block:'start',inline:'nearest',behavior:'instant'});}catch(err){topA.scrollIntoView(true);}
    try{topA.focus({preventScroll:false});}catch(err){}
  }
  /* Safari no deja que el recuadro mueva la página de Wix. Si después de intentarlo
     el comienzo no quedó a la vista, la página nueva se dibuja justo donde se está mirando
     (con un espacio arriba que se recorre de forma natural y desaparece solo). */
  var shift=0;
  function clearShift(){ if(!shift) return; document.body.style.marginTop=''; document.documentElement.style.background=''; shift=0; }
  function visibleTop(cb){
    if(!('IntersectionObserver' in window)) return cb(null);
    var io=new IntersectionObserver(function(es){ io.disconnect(); var e=es[0]; cb(e.isIntersecting? e.intersectionRect.top : null); });
    io.observe(document.body);
  }
  function checkTop(){
    if(!('IntersectionObserver' in window)) return;
    var io=new IntersectionObserver(function(es){ io.disconnect();
      if(es[0].isIntersecting) return;               /* el comienzo ya está a la vista */
      visibleTop(function(v){
        if(v==null || v<40) return;
        v=Math.round(v + (window.scrollY||0));
        shift=v;
        document.documentElement.style.background='#F3F5F9';
        document.body.style.marginTop=v+'px';
        try{ window.scrollTo(0,0); }catch(err){}
      });
    },{threshold:[0]});
    io.observe(topA);
  }
  window.addEventListener('scroll',function(){
    if(shift && (window.scrollY||0) >= shift){ var y=window.scrollY-shift; clearShift(); window.scrollTo(0,y); }
  },{passive:true});
  function show(page, anchor, init){
    var v=document.querySelector('main.fijo > .view[data-page="'+page+'"]'); if(!v) return;
    views.forEach(function(x){x.hidden=(x!==v);});
    if(window.maishaFit) window.maishaFit();
    clearShift();
    if(!init){toTop(); setTimeout(toTop,60); setTimeout(toTop,350);}
    var mm=document.getElementById('mobile-menu'); if(mm){mm.hidden=true;var b=document.getElementById('burger');if(b)b.setAttribute('aria-expanded','false');}
    if(document.activeElement&&document.activeElement.blur) document.activeElement.blur();
    var menu=document.querySelector('.menu'); if(menu){menu.classList.add('nav-lock');setTimeout(function(){menu.classList.remove('nav-lock');},700);}
    document.querySelectorAll('.menu > li > a').forEach(function(a){a.toggleAttribute('aria-current',a.getAttribute('data-go')===page||(page==='historia'||page==='equipo')&&a.getAttribute('data-go')==='nosotros'||page.indexOf('programa-')===0&&a.textContent.trim().indexOf('Programas')===0);});
  }
  document.addEventListener('click',function(e){
    var st=e.target.closest&&e.target.closest('[data-store]');
    if(st){e.preventDefault();e.stopPropagation();try{window.top.location.href=st.href;}catch(err){window.open(st.href,'_blank','noopener');}return;}
    var a=e.target.closest&&e.target.closest('[data-go]'); if(!a) return;
    e.preventDefault(); e.stopPropagation(); show(a.getAttribute('data-go'), a.getAttribute('data-anchor'));
  },true);
  show('index', null, true);
})();</script>'''


def spa_links(soup, current):
    for a in soup.find_all('a', href=True):
        h = a['href']
        m = re.match(r'^(?:https://rosariotezanos\.wixsite\.com/my-site-9)?/?([\w-]*)$', h) if a.has_attr('data-wix') else None
        if a.has_attr('data-wix'):
            page = (m.group(1) if m else '') or 'index'
            a['href'] = '#'; a['data-go'] = page; del a['data-wix']
    return soup


def build_spa():
    os.makedirs(SPA_OUT, exist_ok=True)
    base = BeautifulSoup(with_buttons(W.page_code('index', chrome=True)), 'html.parser')
    styles, seen, scripts = [], set(), []
    for n in ['index', 'nosotros', 'voluntariado', 'dona', 'market', 'programa-acogida', 'programa-educacion']:
        for st in src(n).find_all('style'):
            t = st.string or ''
            if t and t not in seen:
                seen.add(t); styles.append(t)
    for n in ['dona']:
        doc = src(n)
        for sc in doc.find_all('script'):
            t = sc.string or ''
            if t and 'maishaCart={' not in t and 'IntersectionObserver' not in t and 'MAISHA_INFRAME' not in t and t not in scripts:
                if n == 'dona' and "'.tabs button'" in t: scripts.append(t)
                if n == 'market' and 'PRODUCTS' in t: scripts.append(t)
    for st in base.find_all('style'):
        st.decompose()
    main = base.find('main'); main.clear(); main['class'] = 'fijo'
    for pi, name in enumerate(SPA_PAGES):
        parts = PAGES[name][2]()
        v = BeautifulSoup(f'<div class="view" data-page="{name}">' + add_fillers('\n'.join(parts), pi, name) + '</div>', 'html.parser')
        main.append(v)
    # el carrito de la tienda (fuera de main en la página original)

    # links de Wix -> navegación interna
    for a in base.find_all('a', attrs={'data-wix': True}):
        h = a.get('href', '')
        page = h.replace(WIX, '').strip('/') or 'index'
        del a['data-wix']
        if page == 'market':
            a['href'] = STORE_URL; a['data-store'] = '1'
        else:
            a['href'] = '#'; a['data-go'] = page
    # anclas internas originales de Nosotros (kibera, memorias, somos)
    for a in base.select('a[data-go="nosotros"]:not([data-anchor])'):
        txt = a.get_text(' ', strip=True).lower()
        for key, anc in (('kenia', 'kibera'), ('memoria', 'memorias'), ('quiénes', 'somos')):
            if key in txt: a['data-anchor'] = anc
    css = '\n'.join(styles) + FIX_CSS.replace('__BASE__', W.BASE) + heights_css() + FILL_CSS + '\n.view[hidden]{display:none!important}main.fijo>.view{display:contents}'
    st = base.new_tag('style'); st.string = css
    (base.find('head') or base).append(st)
    js = NAV_JS.replace("window.MAISHA_INFRAME=true;", "window.MAISHA_INFRAME=true;").replace("a[data-wix]", "a[data-nolink]")
    fit = FIT_JS.replace("var secs=[].slice.call(m.children);", "var secs=[];").replace(
        "  var base=secs.map(function(s){return parseFloat(getComputedStyle(s).paddingBottom)||0;});\n  function fit(){",
        "  var base=[];\n  function fit(){\n    var v=m.querySelector('.view:not([hidden])'); if(!v) return;\n    if(v._secs){secs=v._secs;base=v._base;}else{secs=[].slice.call(v.children).filter(function(x){return x.tagName==='SECTION';});base=secs.map(function(s){return parseFloat(getComputedStyle(s).paddingBottom)||0;});v._secs=secs;v._base=base;}"
    ).replace("  fit(); window.addEventListener", "  window.maishaFit=fit; fit(); window.addEventListener").replace(
        "secs.forEach(function(s){ro.observe(s.firstElementChild||s);});", "[].forEach.call(m.querySelectorAll('.view > section'),function(s){ro.observe(s.firstElementChild||s);});")
    extra = ''.join('<script>' + t + '</script>' for t in scripts)
    base.find('body').append(BeautifulSoup('<script>window.MAISHA_INFRAME=true;</script>' + extra + fit + SPA_JS, 'html.parser'))
    t = base.find('title')
    if t: t.string = 'Fundación Maisha'
    out = str(base)
    from PIL import Image
    def dims(mm):
        rel = mm.group(1)
        try:
            with Image.open(os.path.join(W.ROOT, rel)) as im: w, h = im.size
        except Exception:
            return mm.group(0)
        return f'<img src="{W.BASE}{rel}" width="{w}" height="{h}"'
    out = re.sub(r'<img src="' + re.escape(W.BASE) + r'(img/[^"]+)"(?![^>]*\bwidth=)', dims, out)
    open(os.path.join(SPA_OUT, 'maisha.html'), 'w', encoding='utf-8').write(out)
    tpl = open(os.path.join(W.OUT, 'index.html'), encoding='utf-8').read()
    page = (tpl[:tpl.index('<h1>')] + '<h1>Maisha · un solo código para Wix</h1>'
            f'<p class="lead">Todo el sitio en un código, con menú, pie de página y botones. Cada botón muestra su página dentro del mismo código. '
            f'Altura del elemento: <b>{H["desktop"]:,} px</b> en computador, <b>{H["tablet"]:,} px</b> en tablet y <b>{H["mobile"]:,} px</b> en celular.</p>'.replace(',', '.')
            + f'''<section class="it"><div class="top"><div><h2>Sitio completo</h2><p>Pégalo en la página de inicio de Wix · {len(out)//1024} KB</p></div>
  <button type="button" data-i="maisha">Copiar código</button></div>
  <textarea id="c-maisha" readonly spellcheck="false">{html.escape(out)}</textarea></section>'''
            + tpl[tpl.index('</main><script>'):])
    open(os.path.join(SPA_OUT, 'index.html'), 'w', encoding='utf-8').write(page)
    return len(out)


if __name__ == '__main__' and '--spa' in sys.argv:
    print('spa', build_spa() // 1024, 'KB')
