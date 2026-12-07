/* Un solo toque para ver una obra en el celular (iPhone / Safari).
   Safari solo deja sonar un video de YouTube si el toque cae sobre el propio reproductor.
   Por eso, en pantallas táctiles, el reproductor queda cargado (casi invisible) justo encima
   de la portada: el toque del visitante lo hace partir y entonces se abre la sala en negro.
   o = { sala, rep, blanco:()=>Element, id:()=>idYouTube|null, listo:player=>{}, estado:n=>{}, abrir:()=>{} } */
window.armarToque=function(o){
  if(!matchMedia('(hover:none) and (pointer:coarse)').matches) return false;
  document.documentElement.classList.add('toque');
  const st=document.createElement('style');
  st.textContent='.toque .sala:not(.abierta){display:flex!important;opacity:.012!important;background:transparent!important;pointer-events:none!important;transition:none!important}'+
    '.toque .sala:not(.abierta)>*:not(.rep){visibility:hidden!important}'+
    '.toque .sala:not(.abierta) .rep{position:fixed!important;pointer-events:auto!important;aspect-ratio:auto!important;max-width:none!important;max-height:none!important;margin:0!important;transform:none!important}'+
    '.toque .sala:not(.abierta) .rep>:not(iframe):not(#yt){display:none!important}';
  document.head.appendChild(st);
  const {sala,rep}=o; let p=null, armado=null, abierta=false;
  const fuera=()=>Object.assign(rep.style,{left:'-3000px',top:'0px',width:'10px',height:'10px'});
  function ubicar(){
    const ab=sala.classList.contains('abierta');
    if(ab){ if(!abierta){ abierta=true; ['left','top','width','height'].forEach(k=>rep.style[k]=''); } }
    else {
      if(abierta){ abierta=false; armado=null; }
      const id=o.id(), b=o.blanco(), r=b&&b.getBoundingClientRect();
      /* nunca encima del menú abierto ni del encabezado: ahí el toque es para navegar */
      const menu=document.querySelector('.menu-movil.abierto,.telon.entra'), cab=document.querySelector('.cab');
      const arriba=r?Math.max(r.top,cab?cab.getBoundingClientRect().bottom:0):0, alto=r?Math.min(r.bottom,innerHeight)-arriba:0;
      if(!id||!r||menu||r.width<40||alto<40) fuera();
      else { Object.assign(rep.style,{left:r.left+'px',top:arriba+'px',width:r.width+'px',height:alto+'px'});
        if(p&&p.cueVideoById&&id!==armado){ armado=id; p.cueVideoById(id); } }
    }
    requestAnimationFrame(ubicar);
  }
  fuera(); requestAnimationFrame(ubicar);
  (function crear(){
    if(!(window.YT&&YT.Player&&YT.loaded)){ setTimeout(crear,150); return; }
    const id=o.id(); armado=id;
    const nuevo=new YT.Player('yt',{host:'https://www.youtube-nocookie.com',videoId:id||'',
      playerVars:o.vars||{controls:0,rel:0,playsinline:1,modestbranding:1,iv_load_policy:3,disablekb:1,fs:0},
      events:{onReady:()=>{ p=nuevo; o.listo(nuevo); },
        onStateChange:e=>{ o.estado&&o.estado(e.data); if((e.data===1||e.data===3)&&!sala.classList.contains('abierta')) o.abrir(); }}});
  })();
  return true;
};
