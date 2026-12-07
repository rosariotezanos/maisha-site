(function(){
  var burger=document.getElementById('burger'), mm=document.getElementById('mobile-menu');
  if(burger&&mm){
    burger.addEventListener('click',function(){var o=mm.hidden;mm.hidden=!o;burger.setAttribute('aria-expanded',String(o));});
    mm.addEventListener('click',function(e){if(e.target.tagName==='A'){mm.hidden=true;burger.setAttribute('aria-expanded','false');}});
  }
  var nl=document.getElementById('nl-form');
  if(nl) nl.addEventListener('submit',function(e){e.preventDefault();document.getElementById('nl-msg').textContent='¡Gracias! Te escribiremos con novedades desde Chile y Kenia.';nl.reset();});
  document.querySelectorAll('form[data-demo]').forEach(function(f){
    f.addEventListener('submit',function(e){e.preventDefault();var m=f.querySelector('.ok-msg');if(m)m.hidden=false;});
  });
  document.querySelectorAll('[data-copy]').forEach(function(b){
    b.addEventListener('click',function(){
      var t=b.getAttribute('data-copy'), lbl=b.textContent;
      var done=function(){b.textContent='Copiado';setTimeout(function(){b.textContent=lbl;},1400);};
      try{navigator.clipboard.writeText(t).then(done,function(){done();});}catch(err){done();}
    });
  });
  // Cart badge (shared with the Market page)
  window.maishaCart={
    read:function(){try{return JSON.parse(localStorage.getItem('maisha-cart')||'[]');}catch(e){return [];}},
    write:function(c){try{localStorage.setItem('maisha-cart',JSON.stringify(c));}catch(e){} window.maishaCart.badge(c);},
    badge:function(c){var n=(c||window.maishaCart.read()).reduce(function(a,i){return a+i.q;},0);document.querySelectorAll('[data-cart-count]').forEach(function(el){el.textContent=n;el.hidden=!n;});}
  };
  window.maishaCart.badge();
})();

// Aparición suave de textos y tarjetas al hacer scroll + conteo de cifras
(function(){
  var els=[].slice.call(document.querySelectorAll('[data-reveal]'));
  if(!els.length||!('IntersectionObserver' in window)) return;
  var reduce=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
  function count(b){
    var to=+b.getAttribute('data-count'), suf=b.getAttribute('data-suffix')||'', t0=null, dur=1400;
    if(reduce||!to){return;}
    function step(t){ if(!t0)t0=t; var k=Math.min(1,(t-t0)/dur), e=1-Math.pow(1-k,3);
      b.textContent=Math.round(to*e).toLocaleString('es-CL')+suf; if(k<1) requestAnimationFrame(step); }
    b.textContent='0'+suf; requestAnimationFrame(step);
  }
  function show(el){ if(el.classList.contains('is-in')) return; el.classList.add('is-in');
    el.querySelectorAll('[data-count]').forEach(count); }
  // Lo que ya está en pantalla al cargar se queda visible; solo se anima lo que está más abajo
  var vh=window.innerHeight;
  els.forEach(function(el){ if(el.getBoundingClientRect().top<vh*0.92) el.classList.add('is-in'); });
  document.documentElement.classList.add('reveal-on');
  var io=new IntersectionObserver(function(entries){
    entries.forEach(function(en){ if(en.isIntersecting){ show(en.target); io.unobserve(en.target); } });
  },{rootMargin:'0px 0px -8% 0px',threshold:0.12});
  els.forEach(function(el){ if(!el.classList.contains('is-in')) io.observe(el); });
})();

// Videos: se reproducen dentro de la página en el sitio publicado; si la página está embebida (vista previa), se abren en YouTube
(function(){
  // En la vista previa de Claude no se pueden incrustar videos: ahí se abren en YouTube
  var ao = location.ancestorOrigins, inClaude = false;
  if (ao) for (var i = 0; i < ao.length; i++) if (/claude\.(ai|site)|anthropic/.test(ao[i])) inClaude = true;
  if(inClaude) return;
  document.querySelectorAll('[data-video]').forEach(function(a){
    a.addEventListener('click',function(ev){
      ev.preventDefault();
      var box=a.classList.contains('vcard')?a.querySelector('.vthumb'):a;
      if(box.querySelector('iframe')) return;
      var f=document.createElement('iframe');
      f.src='https://www.youtube-nocookie.com/embed/'+a.getAttribute('data-video')+'?autoplay=1&rel=0';
      f.title=a.getAttribute('aria-label')||'Video';
      f.allow='autoplay; encrypted-media; picture-in-picture; fullscreen';
      f.allowFullscreen=true;
      box.appendChild(f);
    });
  });
})();

// Dentro de Wix: los links entre páginas abren la página de Wix correspondiente.
// Con el código Velo de la página: misma pestaña. Sin él: pestaña nueva (Wix no deja cambiar la página desde el recuadro).
(function(){
  if (window.self === window.top || window.MAISHA_INFRAME) return;
  var ao = location.ancestorOrigins, top = '';
  if (ao && ao.length) top = ao[ao.length - 1];
  else if (document.referrer) { try { top = new URL(document.referrer).origin; } catch(e){} }
  if (/claude\.(ai|site)|anthropic/.test(top)) return;
  var VERCEL = 'https://maisha-site.vercel.app/';
  var WIX_PATHS = { 'https://rosariotezanos.wixsite.com': '/my-site-9' };
  var host = top.replace(/^https?:\/\//, '');
  var published = top && !/(^|\.)wix\.com$|editor\.wix|wixstudio\.com$|filesusr\.com$|parastorage|vercel\.app$/.test(host);
  var base = published ? top + (WIX_PATHS[top] || '') : '';
  var velo = false;
  window.addEventListener('message', function(e){ if (e.data && e.data.type === 'maisha-velo') velo = true; });
  try { window.parent.postMessage({ type: 'maisha-hello' }, '*'); } catch(e){}
  document.addEventListener('click', function(ev){
    var a = ev.target.closest && ev.target.closest('a[href]');
    if (!a || a.target === '_blank' || a.hasAttribute('data-video')) return;
    var href = a.getAttribute('href');
    if (/^(https?:|mailto:|tel:)/.test(href) || /\.pdf$/.test(href)) return;
    var m = href.match(/^([\w-]+)(?:\.html)?(#[\w-]*)?$/);
    if (!m) return; // anclas dentro de la misma página (#equipo) siguen funcionando aquí
    ev.preventDefault();
    var page = m[1] === 'index' ? '' : m[1];
    if (velo) { window.parent.postMessage({ type: 'maisha-goto', path: '/' + page }, '*'); return; }
    if (base) { window.open(base + (page ? '/' + page : ''), '_blank', 'noopener'); return; }
    // Vista previa / editor de Wix: mostrar la página dentro del mismo recuadro
    location.href = VERCEL + (page || '') + (m[2] || '');
  }, true);
})();
