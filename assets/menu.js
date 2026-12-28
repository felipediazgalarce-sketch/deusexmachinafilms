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
/* Idioma: solo el actual a la vista; al tocarlo (o al pasar el cursor) se despliegan los otros dos a su izquierda.
   Celular: junto al menú. Computador: al final del menú. Al pie, los tres con su nombre. */
(function(){
  const L=(document.documentElement.lang||'en').slice(0,2), N={en:'English',es:'Español',de:'Deutsch'};
  const T={en:'Language',es:'Idioma',de:'Sprache'}[L]||'Language';
  const R=['en','es','de'].map(l=>{ const k=document.querySelector('link[rel="alternate"][hreflang="'+l+'"]'); return k&&[l,new URL(k.href).pathname]; }).filter(Boolean);
  if(R.length<2||!N[L]) return;
  /* en una obra (#obra) se mantiene la misma obra al cambiar de idioma */
  const conObra=n=>n.addEventListener('click',e=>{ const a=e.target.closest('a'); if(a&&location.hash) a.href=a.pathname+location.hash; },true);
  function plegar(n){
    n.innerHTML='<span class="otros">'+R.filter(r=>r[0]!==L).map(r=>'<a href="'+r[1]+'" lang="'+r[0]+'" hreflang="'+r[0]+'" aria-label="'+N[r[0]]+'">'+r[0].toUpperCase()+'</a>').join('')+'</span>'+
      '<button type="button" aria-expanded="false" aria-label="'+T+': '+N[L]+'">'+L.toUpperCase()+'</button>';
    const b=n.querySelector('button'), poner=x=>{ n.classList.toggle('abierto',x); b.setAttribute('aria-expanded',x?'true':'false'); };
    b.addEventListener('click',()=>poner(!n.classList.contains('abierto')));
    document.addEventListener('click',e=>{ if(!n.contains(e.target)) poner(false); });
    document.addEventListener('keydown',e=>{ if(e.key==='Escape') poner(false); });
    conObra(n); n.classList.add('plegado');
  }
  const pc=document.querySelector('.cab nav .idiomas, header nav .idioma'); if(pc) plegar(pc);
  const boton=document.getElementById('menu-btn')||document.querySelector('header .burger');
  if(boton){ const n=document.createElement('span'); n.className='idiomas-movil'; plegar(n); boton.before(n); }
  const pie=[...document.querySelectorAll('footer')].pop();
  if(pie){ const n=document.createElement('div'); n.className='idiomas-pie';
    n.innerHTML=R.map(r=>'<a href="'+r[1]+'" lang="'+r[0]+'" hreflang="'+r[0]+'"'+(r[0]===L?' aria-current="true"':'')+'>'+N[r[0]]+'</a>').join(''); conObra(n); pie.appendChild(n); }
})();
