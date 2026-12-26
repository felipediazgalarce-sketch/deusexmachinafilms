/* Botón del menú del celular: tres líneas (abierto: una X), sin palabras.
   Cada página sigue abriendo y cerrando su menú como antes; aquí solo se dibuja el ícono. */
(function(){
  const mb=document.getElementById('menu-btn'), mm=document.getElementById('menu-movil');
  if(!mb||!mm) return;
  const s=document.createElement('style');
  s.textContent='#menu-btn{width:44px;height:44px;display:none;align-items:center;justify-content:center;padding:0;margin-right:-10px;font-size:0}'+
    '#menu-btn svg{display:block;width:28px;height:28px}'+
    '@media (max-width:900px){#menu-btn{display:flex!important}}'+
    /* menú abierto: fondo blanco y letras negras, como el resto del sitio */
    '.menu-movil{background:#f7f6f3!important}.menu-movil a,.menu-movil span{color:#0a0a0a!important}.menu-movil a:hover{color:#0aa1b8!important}'+
    '.cab.menu-abierto{color:#0a0a0a!important;background:#f7f6f3!important}';
  document.head.appendChild(s);
  const LINEAS='<svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M4 8h20M4 14h20M4 20h20"/></svg>';
  const EQUIS='<svg viewBox="0 0 28 28" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M6.5 6.5l15 15M21.5 6.5l-15 15"/></svg>';
  function pintar(){
    const ab=mm.classList.contains('abierto'), q=ab?'x':'l';
    if(mb.dataset.icono===q&&mb.querySelector('svg')) return;
    mb.dataset.icono=q; mb.innerHTML=ab?EQUIS:LINEAS;
    mb.setAttribute('aria-label',ab?'close menu':'menu'); mb.setAttribute('aria-expanded',ab?'true':'false');
  }
  pintar();
  new MutationObserver(pintar).observe(mm,{attributes:true,attributeFilter:['class']});
  new MutationObserver(()=>{ if(!mb.querySelector('svg')){ mb.dataset.icono=''; pintar(); } }).observe(mb,{childList:true,characterData:true,subtree:true});
})();
/* Celular: EN · ES · DE a la vista, al lado del menú, en todas las páginas */
(function(){
  const boton=document.getElementById('menu-btn')||document.querySelector('header .burger'); if(!boton) return;
  const L=(document.documentElement.lang||'en').slice(0,2), n=document.createElement('span');
  n.className='idiomas-movil';
  n.innerHTML=['en','es','de'].map(l=>{ const k=document.querySelector('link[rel="alternate"][hreflang="'+l+'"]'); if(!k) return '';
    return '<a href="'+new URL(k.href).pathname+'" lang="'+l+'"'+(l===L?' aria-current="true"':'')+'>'+l.toUpperCase()+'</a>'; }).join('');
  /* en una obra (#obra) se mantiene la misma obra al cambiar de idioma */
  n.addEventListener('click',e=>{ const a=e.target.closest('a'); if(a&&location.hash) a.href=a.pathname+location.hash; },true);
  boton.before(n);
})();
