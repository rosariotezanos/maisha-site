#!/usr/bin/env python3
"""Códigos para Wix SIN menú, SIN pie de página y SIN botones ni links de navegación.

Los botones se ponen a mano en Wix. Se mantienen solo los elementos interactivos
que no navegan: videos, cuadros de los ODS, formularios y pestañas.
Salida: site/wix-sin-botones/index.html
Uso: python3 _build/wix_sin_botones.py   (después de build.py --deploy)
"""
import html, os, re, sys
from bs4 import BeautifulSoup

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wix_codigo as W

OUT = os.path.join(W.SITE, 'wix-sin-botones')

EXTRA_CSS = """
.prog,.way,.vcard{cursor:default}
.prog:hover,.way:hover{transform:none!important;border-color:var(--line)!important}
.way:hover img,.prog:hover img{transform:none!important}
.prog .info{margin-top:auto;padding-top:10px;font:600 .82rem var(--display);color:var(--orange-ink)}
.way .info{font-weight:600;color:var(--orange);font-size:.95rem}
.pdfs{display:flex;flex-wrap:wrap;gap:14px;margin-top:18px;font-size:.95rem}
.pdfs a{color:var(--orange-ink);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.navy-panel .pdfs a,.impact .pdfs a{color:var(--orange-ink)}
.mail{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-top:18px;padding:16px 18px;border-radius:14px;background:var(--card);border:1px solid var(--line)}
.mail b{font:600 1.1rem var(--display);color:var(--ink)}
.give{display:grid;grid-template-columns:1.1fr 1fr;gap:40px;align-items:center;padding:40px 44px}
.give .bank{max-width:460px;width:100%}
.bank{display:grid;grid-template-columns:auto 1fr auto;gap:8px 14px;align-items:center;font-size:.95rem;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px}
.bank span{color:var(--muted)}
.bank b{font-weight:600;font-variant-numeric:tabular-nums;color:var(--ink)}
.copy{font:600 .78rem var(--body);border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:999px;padding:.4em .9em;cursor:pointer}
.copy:hover{border-color:var(--orange)}
@media (max-width:860px){.give{grid-template-columns:1fr;padding:28px 22px}}
"""

MAIL = 'contacto@fundacionmaisha.com'
PDF_ES = 'https://b0e00a.filesusr.com/ugd/b0e00a_6677f65832fa480da73c89d214e3fc56.pdf'
PDF_EN = 'https://b0e00a.filesusr.com/ugd/b0e00a_74d05944a801482ab61b5788d00f0738.pdf'
BANK = ('<div class="bank"><span>Banco</span><b>BCI · Cuenta corriente</b><span></span>'
        '<span>N° cuenta</span><b>28988957</b><button class="copy" type="button" data-copy="28988957">Copiar</button>'
        '<span>RUT</span><b>65.142.454-2</b><button class="copy" type="button" data-copy="65.142.454-2">Copiar</button>'
        '<span>Email</span><b>donaciones@fundacionmaisha.com</b><span></span></div>')


def frag(soup, markup):
    return BeautifulSoup(markup, 'html.parser')


def strip(doc, name):
    soup = BeautifulSoup(doc, 'html.parser')
    S = lambda sel: soup.select(sel)
    # --- Inicio
    for el in S('.prog .go'):
        el.decompose()
    info = {'voluntariado': 'Postula escribiendo a ' + MAIL, 'dona': 'Aportes desde $10.000 al mes', 'market': 'Productos 100% solidarios, hechos en Kenia'}
    for a in S('a.way'):
        key = a.get('href', '').split('.')[0]
        go = a.select_one('.go')
        if go: go.replace_with(frag(soup, f'<span class="info">{info.get(key, "")}</span>'))
    for el in S('.memo a.btn'):
        el.replace_with(frag(soup, f'<p class="pdfs"><a href="{PDF_ES}" target="_blank" rel="noopener">Descargar Memoria 2025 (PDF)</a></p>'))
    # --- Nosotros: memorias como links de descarga
    for div in soup.find_all('div', style=True):
        if 'display:flex;gap:12px;flex-wrap:wrap;margin-top:24px' in div['style'] and div.select('a.btn'):
            div.replace_with(frag(soup, f'<p class="pdfs"><a href="{PDF_ES}" target="_blank" rel="noopener">Memoria 2025 · Español (PDF)</a><a href="{PDF_EN}" target="_blank" rel="noopener">Annual Report 2025 · English (PDF)</a></p>'))
    # --- Programas: sin "otros programas"; la tarjeta final pasa a datos para donar
    for el in S('.others'):
        prev = el.find_previous_sibling('p')
        if prev and 'Otros programas' in prev.get_text(): prev.decompose()
        el.decompose()
    for card in S('.cta-card'):
        card.replace_with(frag(soup, f'<div class="panel give"><div><p class="eyebrow">Cómo ayudar</p><h2 class="h2" style="margin-top:10px">Sostén este programa con un aporte</h2>'
                                     f'<p class="lead" style="margin-top:12px;font-size:1.05rem">Puedes donar por transferencia o hacerte socio con un aporte mensual. Todo lo recaudado llega al trabajo en Kibera.</p></div>{BANK}</div>'))
    # --- Voluntariado
    for li in S('.steps li'):
        a = li.select_one('a.link')
        if a: a.decompose()
    steps = S('.steps li')
    if steps:
        steps[0].select_one('p').string = 'Pídelo escribiendo a ' + MAIL + '. Ahí están los programas y los requisitos para viajar a Kenia.'
        steps[1].select_one('h3').string = 'Escríbenos'
        steps[1].select_one('p').string = 'Cuéntanos quién eres, tu profesión y en qué programa te gustaría participar.'
    for form in S('.vform form'):
        form.replace_with(frag(soup, f'<div><h2 class="h2">Quiero ser voluntario</h2><p class="lead" style="margin:10px 0 0;font-size:1.05rem">'
                                     '¡Estamos muy felices de que quieras ser parte de la familia Maisha! Escríbenos y la coordinación de voluntariado te contactará.</p>'
                                     f'<div class="mail"><b>{MAIL}</b><button class="copy" type="button" data-copy="{MAIL}">Copiar</button></div></div>'))
    # --- Dona: sin formulario ni pestañas, datos siempre visibles
    for el in S('.tabs, #mensual'): el.decompose()
    for el in S('#unico'):
        el.attrs.pop('hidden', None); el.attrs.pop('role', None)
        h = el.select_one('h2')
        if h: h.string = 'Cómo donar'
    for sc in soup.find_all('script'):
        if sc.string and "querySelectorAll('.tabs button')" in sc.string: sc.decompose()
    # --- Generales
    for el in S('a.btn, span.btn, a.link, .go, .vmore, .subnav, .crumbs, .phero-cta, .hero .row, .help a, .memoria-cta'):
        el.decompose()
    for a in soup.find_all('a'):
        href = a.get('href', '')
        if a.has_attr('data-video') or href.startswith(('mailto:', 'tel:')) or href.endswith('.pdf'):
            continue
        a.name = 'div'
        for attr in ('href', 'target', 'rel', 'aria-label'):
            a.attrs.pop(attr, None)
    out = str(soup)
    return out.replace('</body>', '<style>' + EXTRA_CSS + '</style></body>', 1)


def build():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for name, label, url in [p for p in W.PAGES if p[0] != 'market']:
        code = strip(W.page_code(name), name)
        items.append(f'''<section class="it">
  <div class="top"><div><h2>{html.escape(label)}</h2><p>URL de la página en Wix: <code>{html.escape(url)}</code> · {len(code)//1024} KB</p></div>
  <button type="button" data-i="{name}">Copiar código</button></div>
  <textarea id="c-{name}" readonly spellcheck="false">{html.escape(code)}</textarea>
</section>''')
    tpl = open(os.path.join(W.OUT, 'index.html'), encoding='utf-8').read()
    head = tpl[:tpl.index('<h1>')]
    script = tpl[tpl.index('</main><script>'):]
    page = (head + '<h1>Código del sitio para Wix · sin botones</h1>'
            '<p class="lead">Sin menú, sin pie de página y sin botones ni links: los botones se agregan a mano en Wix. '
            'La navegación se hace con el menú de Wix y los botones del banner. Se mantienen los videos y los cuadros de los ODS.</p>' + ''.join(items) + script)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)


if __name__ == '__main__':
    build()
    print('ok')
