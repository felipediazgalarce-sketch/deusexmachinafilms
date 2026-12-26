/* Página de una película: portada en movimiento, reproductor propio sobre YouTube, menú y telón.
   El texto ya viene escrito en el HTML; aquí solo se mueve lo que se toca. */
(function(){
  const $=id=>document.getElementById(id), P=window.PELICULA;
  const portada=$('portada'), pimg=$('portada-img'), movil=$('movil'), cp=$('cursor-play'), sala=$('sala'), rep=$('rep'), pp=$('pp'), son=$('son'), barra=$('barra'), tiempo=$('tiempo');
  const marcoEl=portada.querySelector('.marco');
  movil.muted=true; movil.addEventListener('playing',()=>movil.classList.add('listo')); movil.play().catch(()=>{});
  if(!movil.paused&&movil.readyState>2) movil.classList.add('listo');

  portada.addEventListener('mousemove',e=>{ cp.style.left=e.clientX+'px'; cp.style.top=e.clientY+'px'; cp.classList.add('on'); });
  portada.addEventListener('mouseleave',()=>cp.classList.remove('on'));

  const fmt=s=>{ s=Math.max(0,Math.floor(s||0)); return Math.floor(s/60)+':'+String(s%60).padStart(2,'0'); };
  let yt=null, sonando=false, mudo=false;
  const estado=s=>{ sonando=s; rep.classList.toggle('pausado',!s); pp.innerHTML='<i class="ico ico-'+(s?'pausa':'play')+'" aria-hidden="true"></i>'; };
  const api=P.yt&&new Promise(r=>{ window.onYouTubeIframeAPIReady=r; const s=document.createElement('script'); s.src='https://www.youtube.com/iframe_api'; document.head.appendChild(s); });

  const vapi=P.vimeo&&new Promise(r=>{ ['https://player.vimeo.com','https://i.vimeocdn.com','https://f.vimeocdn.com'].forEach(h=>{ const l=document.createElement('link'); l.rel='preconnect'; l.href=h; document.head.appendChild(l); });
    const s=document.createElement('script'); s.src='https://player.vimeo.com/api/player.js'; s.onload=r; document.head.appendChild(s); });

  /* La portada crece hasta llenar la pantalla al abrir, y vuelve a su lugar al cerrar (en computador) */
  const grande=()=>innerWidth>900;
  function foto(){
    const m=origen===marcoEl?movil:tl.querySelector('video');
    try{ if(m.readyState>=2&&m.videoWidth){ const c=document.createElement('canvas'); c.width=m.videoWidth; c.height=m.videoHeight; c.getContext('2d').drawImage(m,0,0); return c; } }catch(e){}
    const im=document.createElement('img'); im.src=pimg.src; return im;
  }
  const ubicar=(el,r)=>Object.assign(el.style,{left:r.left+'px',top:r.top+'px',width:r.width+'px',height:r.height+'px'});
  const llena=()=>({left:0,top:0,width:innerWidth,height:innerHeight});
  const tl=$('teaser-lado'); let origen=marcoEl, fuente=P.local;
  function expandir(){
    if(!grande()) return;
    const el=foto(); el.className='crece'; ubicar(el,origen.getBoundingClientRect()); document.body.appendChild(el);
    sala.style.opacity='0'; void el.offsetWidth; ubicar(el,llena());
    setTimeout(()=>{ sala.style.opacity='1'; setTimeout(()=>el.remove(),380); },760);
  }
  function encoger(){
    if(!grande()) return;
    const el=foto(); el.className='crece'; ubicar(el,llena()); document.body.appendChild(el); void el.offsetWidth;
    ubicar(el,origen.getBoundingClientRect());
    setTimeout(()=>{ el.style.opacity='0'; setTimeout(()=>el.remove(),380); },760);
  }
  /* Vimeo o archivo propio: se maneja con las mismas órdenes que YouTube */
  function otro(){
    if(yt){ if(P.local&&yt.cambiar) yt.cambiar(fuente); return yt.playVideo(); }
    const caja=$('yt'), st='position:absolute;inset:0;width:100%;height:100%;border:0;object-fit:contain;background:#000'; let t=0, d=0;
    if(P.local){
      const f=document.createElement('video'); f.src=fuente; f.playsInline=true; f.style.cssText=st; caja.replaceWith(f);
      f.onplay=()=>estado(true); f.onpause=f.onended=()=>estado(false);
      yt={cambiar:s=>{ if(f.getAttribute('src')!==s) f.src=s; },playVideo:()=>f.play().catch(()=>{}),pauseVideo:()=>f.pause(),stopVideo:()=>{f.pause();f.currentTime=0;},mute:()=>{f.muted=true},unMute:()=>{f.muted=false},seekTo:s=>{f.currentTime=s},getCurrentTime:()=>f.currentTime,getDuration:()=>f.duration||0};
      yt.playVideo(); return;
    }
    const f=document.createElement('iframe'); f.allow='autoplay; fullscreen'; f.style.cssText=st; f.src='https://player.vimeo.com/video/'+P.vimeo+'?autoplay=1&controls=0&title=0&byline=0&portrait=0&dnt=1'; caja.replaceWith(f);
    vapi.then(()=>{ const v=new Vimeo.Player(f); v.on('play',()=>estado(true)); v.on('pause',()=>estado(false)); v.on('ended',()=>estado(false)); v.on('timeupdate',x=>{t=x.seconds;d=x.duration});
      yt={playVideo:()=>v.play().catch(()=>{}),pauseVideo:()=>v.pause(),stopVideo:()=>v.pause().then(()=>v.setCurrentTime(0)).catch(()=>{}),mute:()=>v.setMuted(true),unMute:()=>v.setMuted(false),seekTo:s=>v.setCurrentTime(s),getCurrentTime:()=>t,getDuration:()=>d};
      if(!sala.classList.contains('abierta')) yt.stopVideo(); });
  }
  async function abrir(){
    expandir(); sala.classList.add('abierta'); document.body.style.overflow='hidden'; cp.classList.remove('on'); movil.pause();
    if(matchMedia('(max-width:900px)').matches){ const g=sala.querySelector('.girar'); g.style.animation='none'; void g.offsetWidth; g.style.animation='';
      try{ sala.requestFullscreen&&sala.requestFullscreen().then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock('landscape').catch(()=>{})).catch(()=>{}); }catch(e){} }
    if(!P.yt) return otro();
    await api;
    if(yt){ if(!(yt.getVideoData&&yt.getVideoData().video_id===P.yt&&[1,3].includes(yt.getPlayerState()))) yt.loadVideoById(P.yt); return; }
    yt=new YT.Player('yt',{host:'https://www.youtube-nocookie.com',videoId:P.yt,
      playerVars:{autoplay:1,controls:0,rel:0,playsinline:1,modestbranding:1,iv_load_policy:3,disablekb:1,fs:0},
      events:{onStateChange:e=>{ if(e.data===1) estado(true); if(e.data===2||e.data===0) estado(false); }}});
  }
  function cerrar(){
    if(!sala.classList.contains('abierta')) return;
    encoger(); movil.play().catch(()=>{}); try{ document.fullscreenElement&&document.exitFullscreen(); }catch(e){}
    yt&&yt.stopVideo&&yt.stopVideo(); estado(false); sala.classList.remove('abierta'); document.body.style.overflow='';
  }
  const alternar=()=>{ if(yt&&yt.playVideo) sonando?yt.pauseVideo():yt.playVideo(); };
  portada.onclick=e=>{ const t=tl&&P.teaser&&e.target.closest('.teaser-lado'); origen=t?tl:marcoEl; fuente=t?P.teaser:P.local; abrir(); }; pp.onclick=alternar; rep.querySelector('.tapa').onclick=alternar; $('cerrar').onclick=cerrar;
  P.yt&&window.armarToque&&armarToque({sala,rep,blanco:()=>grande()?marcoEl:movil,id:()=>P.yt,listo:p=>{yt=p},estado:n=>{ if(n===1) estado(true); if(n===2||n===0) estado(false); },abrir});
  son.onclick=()=>{ if(!yt) return; mudo=!mudo; mudo?yt.mute():yt.unMute(); son.innerHTML=mudo?SON_NO:SON_SI; };
  barra.onclick=e=>{ if(!yt||!yt.getDuration) return; const r=barra.getBoundingClientRect(); yt.seekTo((e.clientX-r.left)/r.width*yt.getDuration(),true); };
  setInterval(()=>{ if(!yt||!yt.getDuration) return; const t=yt.getCurrentTime(), d=yt.getDuration(); if(d){ barra.firstElementChild.style.width=(t/d*100)+'%'; tiempo.textContent=fmt(t)+' / '+fmt(d); } },400);
  addEventListener('keydown',e=>{ if(e.key==='Escape') cerrar(); });

  /* Menú del celular (el icono lo dibuja menu.js) */
  const mm=$('menu-movil');
  $('menu-btn').onclick=()=>document.querySelector('.cab').classList.toggle('menu-abierto',mm.classList.toggle('abierto'));

  /* Telón de llegada y de salida */
  const telon=document.querySelector('.telon');
  setTimeout(()=>{ telon.className='telon sale'; },80);
  document.addEventListener('click',e=>{
    const a=e.target.closest('a[href]'); if(!a||e.metaKey||e.ctrlKey||/^(https?:|mailto:|tel:|#)/.test(a.getAttribute('href'))) return;
    e.preventDefault(); telon.className='telon'; void telon.offsetWidth; telon.classList.add('entra'); setTimeout(()=>location.href=a.href,750);
  });
  addEventListener('pageshow',e=>{ if(e.persisted) telon.className='telon sale'; });
})();
