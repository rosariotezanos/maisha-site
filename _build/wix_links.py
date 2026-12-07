#!/usr/bin/env python3
"""Códigos para Wix (sin menú ni pie de página) con cada botón apuntando
directo a la página de Wix y abriéndose en la misma pestaña (target="_top").
Salida: site/wix-links/index.html"""
import html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wix_codigo as W

WIX = 'https://rosariotezanos.wixsite.com/my-site-9'
OUT = os.path.join(W.SITE, 'wix-links')


def code(name):
    doc = W.page_code(name)
    doc = doc.replace('<body>', '<body><script>window.MAISHA_INFRAME=true</script>', 1)
    def fix(m):
        page = m.group(1)
        url = WIX if page == 'index' else f'{WIX}/{page}'
        return f'href="{url}" target="_top"'
    return re.sub(r'href="([\w-]+)\.html(?:#[\w-]*)?"', fix, doc)


def build():
    os.makedirs(OUT, exist_ok=True)
    items = []
    for name, label, url in W.PAGES:
        c = code(name)
        items.append(f'''<section class="it">
  <div class="top"><div><h2>{html.escape(label)}</h2><p>URL de la página en Wix: <code>{html.escape(url)}</code> · {len(c)//1024} KB</p></div>
  <button type="button" data-i="{name}">Copiar código</button></div>
  <textarea id="c-{name}" readonly spellcheck="false">{html.escape(c)}</textarea>
</section>''')
    tpl = open(os.path.join(W.OUT, 'index.html'), encoding='utf-8').read()
    page = (tpl[:tpl.index('<h1>')] + '<h1>Código para Wix · botones con link a Wix</h1>'
            f'<p class="lead">Sin menú ni pie de página. Cada botón lleva a su página en <b>{WIX}</b>, en la misma pestaña.</p>'
            + ''.join(items) + tpl[tpl.index('</main><script>'):])
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(page)


if __name__ == '__main__':
    build(); print('ok')
