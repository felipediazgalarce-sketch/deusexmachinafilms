/* Celular: los laureles de cada obra van sobre su imagen, pequeños, como en el escritorio y el home
   (columna a la derecha, de arriba hacia abajo; si son muchos, más columnas hacia la izquierda). */
(function(){
  if(!document.getElementById('ficha')) return;  /* solo en las páginas de obras (el home ya los tiene sobre el video) */
  const mq=matchMedia('(max-width:900px)');
  const st=document.createElement('style');
  st.textContent='.lau-sobre{position:absolute;z-index:3;pointer-events:none;display:flex;flex-direction:column;flex-wrap:wrap-reverse;align-content:flex-start;align-items:flex-end;justify-content:flex-start;gap:4px 6px;padding:8px;box-sizing:border-box}'+
    '.lau-sobre .laurel{flex:0 0 auto;margin:0!important;max-width:none!important;background:var(--blanco,#f7f6f3)!important;filter:drop-shadow(0 1px 4px rgba(0,0,0,.6))!important}'+
    '.lau-sobre .laurel.premio{background:var(--verde-claro,#4fd3e6)!important}'+
    '@media (max-width:900px){.lau-oculto{display:none!important}}';
  document.head.appendChild(st);
  let capa=null, pend=false;
  function medio(){
    for(const id of ['movil','portada-img']){ const e=document.getElementById(id); if(e&&e.offsetHeight>40) return e; }
    return null;
  }
  function armar(){
    pend=false;
    const fuentes=[...document.querySelectorAll('.laureles')].filter(l=>!l.closest('.lau-sobre')&&l.querySelector('.laurel'));
    if(!mq.matches){ fuentes.forEach(l=>l.classList.remove('lau-oculto')); if(capa){ capa.remove(); capa=null; } return; }
    const m=medio();
    if(!m||!fuentes.length){ if(capa){ capa.remove(); capa=null; } return; }
    const padre=m.parentElement; if(getComputedStyle(padre).position==='static') padre.style.position='relative';
    if(!capa||capa.parentElement!==padre){ capa&&capa.remove(); capa=document.createElement('div'); capa.className='lau-sobre'; capa.setAttribute('aria-hidden','true'); padre.appendChild(capa); }
    /* Pandora y otras con franjas negras dentro del video: los laureles van dentro de la imagen, no sobre la franja */
    const fr=m.closest('.franjas')?Math.round(m.offsetHeight*.0907):0;
    const H=m.offsetHeight-2*fr, n=fuentes.reduce((a,l)=>a+l.querySelectorAll('.laurel').length,0);
    /* crecen con el tamaño del video; si la obra tiene uno solo, va más grande */
    const tope=Math.round((n===1?44:30)*Math.max(1,m.offsetWidth/390));
    const alto=Math.max(18,Math.min(tope,Math.floor((H-16)/Math.min(n,6))-4));
    const firma=n+':'+alto+':'+fuentes.map(l=>l.innerHTML.length).join(',');
    Object.assign(capa.style,{left:m.offsetLeft+'px',top:(m.offsetTop+fr)+'px',width:m.offsetWidth+'px',height:H+'px'});
    if(capa.dataset.firma!==firma){
      capa.dataset.firma=firma; capa.innerHTML='';
      fuentes.forEach(l=>l.querySelectorAll('.laurel').forEach(x=>{
        const c=x.cloneNode(true), src=c.style.getPropertyValue('--src'), mag=/magma-2026/.test(src);
        const w0=parseFloat(x.dataset.w)||(x.offsetWidth&&x.offsetHeight?x.offsetWidth*54/x.offsetHeight:80);
        const w=mag?Math.round(alto*212/80):Math.round(w0*alto/54);
        c.removeAttribute('title'); c.style.height=alto+'px'; c.style.width=w+'px'; capa.appendChild(c);
      }));
    }
    fuentes.forEach(l=>l.classList.add('lau-oculto'));
  }
  const pedir=()=>{ if(!pend){ pend=true; setTimeout(armar,40); } };
  const mo=new MutationObserver(pedir);
  ['ficha','sinopsis','portada'].forEach(id=>{ const e=document.getElementById(id); if(e) mo.observe(e,{childList:true,subtree:true,attributes:true,attributeFilter:['class','src']}); });
  addEventListener('resize',pedir); addEventListener('load',pedir);
  document.addEventListener('loadedmetadata',pedir,true); document.addEventListener('load',pedir,true);
  pedir();
})();
