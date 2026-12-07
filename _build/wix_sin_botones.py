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

EXTRA_CSS = '''
.prog,.way,.other,.vcard,.big-vol{cursor:default}
.prog:hover,.way:hover,.other:hover{transform:none}
.crumbs{display:none}
'''


def strip(doc):
    soup = BeautifulSoup(doc, 'html.parser')
    # 1. Botones y links de texto
    for el in soup.select('a.btn, span.btn, a.link, .go, .vmore, .subnav, .crumbs, .phero-cta, .hero .row, .memoria-cta'):
        el.decompose()
    for div in soup.find_all('div'):
        if div.get('style', '').startswith('display:flex;gap:12px;flex-wrap:wrap;margin-top:24px') and not div.get_text(strip=True):
            div.decompose()
    # Botón "Call now" de la línea de apoyo
    for el in soup.select('.help a'):
        el.decompose()
    # 2. Tarjetas que eran links -> tarjetas fijas
    for a in soup.find_all('a'):
        href = a.get('href', '')
        if a.has_attr('data-video') or href.startswith('mailto:') or href.startswith('tel:'):
            continue
        if href.endswith('.pdf'):
            a.decompose(); continue
        a.name = 'div'
        for attr in ('href', 'target', 'rel', 'aria-label'):
            if attr in a.attrs:
                del a.attrs[attr]
    # 3. Contenedores de botones que quedaron vacíos
    for el in soup.select('.row, .cta-card .row'):
        if not el.get_text(strip=True):
            el.decompose()
    out = str(soup)
    return out.replace('</body>', '<style>' + EXTRA_CSS + '</style></body>', 1)


def build():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for name, label, url in W.PAGES:
        code = strip(W.page_code(name))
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
            'Se mantienen los videos, los cuadros de los ODS y los formularios.</p>' + ''.join(items) + script)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)


if __name__ == '__main__':
    build()
    print('ok')
