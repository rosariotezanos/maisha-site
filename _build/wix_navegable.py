#!/usr/bin/env python3
"""Versión para Wix en la que los botones funcionan en la MISMA pestaña.

Wix no deja que el recuadro de código cambie la página de afuera, pero sí lo que
muestra él mismo. Cada código lleva <base> apuntando a site/wix-paginas/, así los
links abren la página correspondiente dentro del mismo recuadro.
Salida: site/wix-paginas/<pagina>.html  y  site/wix-navegable/index.html (copiar)
"""
import html, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wix_codigo as W

PAGES_DIR = os.path.join(W.SITE, 'wix-paginas')
COPY_DIR = os.path.join(W.SITE, 'wix-navegable')
BASE = W.BASE + 'wix-paginas/'


def code(name):
    doc = W.page_code(name)  # sin menú ni pie de página
    doc = doc.replace('<body>', '<body><script>window.MAISHA_INFRAME=true</script>', 1)
    doc = doc.replace('<head>', f'<head><base href="{BASE}">', 1)
    return doc


def build():
    os.makedirs(PAGES_DIR, exist_ok=True); os.makedirs(COPY_DIR, exist_ok=True)
    items = []
    for name, label, url in W.PAGES:
        c = code(name)
        open(os.path.join(PAGES_DIR, name + '.html'), 'w', encoding='utf-8').write(c)
        items.append(f'''<section class="it">
  <div class="top"><div><h2>{html.escape(label)}</h2><p>URL de la página en Wix: <code>{html.escape(url)}</code> · {len(c)//1024} KB</p></div>
  <button type="button" data-i="{name}">Copiar código</button></div>
  <textarea id="c-{name}" readonly spellcheck="false">{html.escape(c)}</textarea>
</section>''')
    tpl = open(os.path.join(W.OUT, 'index.html'), encoding='utf-8').read()
    head = tpl[:tpl.index('<h1>')]
    script = tpl[tpl.index('</main><script>'):]
    page = (head + '<h1>Código para Wix · con botones (misma pestaña)</h1>'
            '<p class="lead">Sin menú ni pie de página. Los botones abren la página que corresponde <b>dentro del mismo recuadro</b>, '
            'en la misma pestaña. El recuadro debe tener el <b>alto de la pantalla</b>.</p>' + ''.join(items) + script)
    open(os.path.join(COPY_DIR, 'index.html'), 'w', encoding='utf-8').write(page)


if __name__ == '__main__':
    build(); print('ok')
