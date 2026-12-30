/* Portada: el icono de play abre el video ahí mismo, a pantalla completa. El título y el resto del cuadro llevan a la ficha.
   Videos de cada obra: si cambia uno en su página, cambiarlo también aquí. */
(function(){
  const YT_DE={'la-perspectiva-del-encuentro':'IdVenghHG8A','el-corazon-no-es-una-bomba':'NNtd6buiv-U',escape:'aDOkN6AmICs','misoginia-pandora':'5uiqnHk1Ly8',
    mystery:'9D0kX6MR5pw','ni-un-dia-mas':'TUz3l6raE_Q','al-aire-el-rio':'lBKFxea5Bzg','paisaje-loa':'wWlojiIOR60','artidanza-2024':'nTpzJ0Pq_Ko',
    blushes:'zNNREmmg2Eo',helix:'sOBAO7SCWIc',venus:'ELj1Lxpu4gc',amateurs:'gQzG00K118A'};
  const clave=a=>(a.getAttribute('href')||'').replace(/\/$/,'').replace(/\.html$/,'').split(/[#\/]/).pop();
  const botones=[...document.querySelectorAll('.panel a.ver')]; if(!botones.length) return;
  const L=(document.documentElement.lang||'en').slice(0,2);
  const T={en:['Close','Play','sound','turn your phone'],es:['Cerrar','Ver','sonido','gira el teléfono'],de:['Schließen','Abspielen','Ton','Handy drehen']}[L]||['Close','Play','sound','turn your phone'];
  const ico=n=>'<i class="ico ico-'+n+'" aria-hidden="true"></i>';
  const parlante=m=>'<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" style="display:block" aria-hidden="true"><path d="M4 9h4l5-4v14l-5-4H4z"/><path d="M16.5 9.2a4 4 0 0 1 0 5.6M19 6.6a7.6 7.6 0 0 1 0 10.8"/>'+(m?'<path d="M3 3.5l18 17"/>':'')+'</svg>';
  const st=document.createElement('style');
  st.textContent='.sala{position:fixed;inset:0;z-index:250;background:#000;display:none;align-items:center;justify-content:center;color:#fff}.sala.abierta{display:flex;animation:salaEntra .35s ease}@keyframes salaEntra{from{opacity:0}}'+
    '.sala button{background:none;border:0;padding:0;color:inherit;cursor:pointer;transition:color .2s}.sala button:hover{color:var(--verde-claro)}'+
    '.sala .rep{position:relative;width:min(100vw,calc(100vh*16/9));aspect-ratio:16/9;background:#000}.sala .rep iframe{position:absolute;inset:0;width:100%;height:100%;border:0}.sala .tapa{position:absolute;inset:0;cursor:pointer}'+
    '.sala .controles{position:absolute;left:0;right:0;bottom:0;display:flex;align-items:center;gap:18px;padding:16px 20px;background:linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.6));opacity:0;transition:opacity .3s}.sala .rep:hover .controles,.sala .rep.pausado .controles{opacity:1}'+
    '.sala .tiempo{font-size:12px;letter-spacing:.08em;min-width:96px;font-variant-numeric:tabular-nums}.sala .barra{flex:1;height:3px;background:rgba(255,255,255,.25);position:relative;cursor:pointer}.sala .barra::before{content:"";position:absolute;inset:-14px 0}.sala .barra i{position:absolute;left:0;top:0;bottom:0;background:var(--verde-claro);width:0}'+
    '.sala #cerrar{position:fixed;top:18px;right:20px;z-index:2}.sala .girar{display:none}'+
    '@media (max-width:900px){.sala .controles{opacity:1}}@media (max-width:900px) and (orientation:portrait){.sala.abierta .girar{display:flex;align-items:center;gap:8px;position:fixed;left:50%;bottom:16%;transform:translateX(-50%);z-index:3;font-family:"Caveat",cursive;font-size:26px;white-space:nowrap;pointer-events:none;animation:avisoGiro 4s ease forwards}}@keyframes avisoGiro{0%,80%{opacity:1}100%{opacity:0}}'+
    /* zona de toque del icono en el celular: más grande que el icono, sin tapar el título */
    '.zona-play{position:absolute;left:50%;top:34%;width:120px;height:84px;transform:translate(-50%,-50%);pointer-events:none}';
  document.head.appendChild(st);
  const sala=document.createElement('div'); sala.className='sala'; sala.id='sala'; sala.setAttribute('role','dialog'); sala.setAttribute('aria-label','Video');
  sala.innerHTML='<button class="cerrar" id="cerrar" aria-label="'+T[0]+'">'+ico('cerrar')+'</button><span class="girar" aria-hidden="true">↻ '+T[3]+'</span>'+
    '<div class="rep pausado"><div id="yt"></div><div class="tapa"></div><div class="controles"><button id="pp" aria-label="'+T[1]+'">'+ico('play')+'</button><span class="tiempo">0:00</span><div class="barra"><i></i></div><button class="son" aria-label="'+T[2]+'">'+parlante(false)+'</button></div></div>';
  document.body.appendChild(sala);
  const $=s=>sala.querySelector(s), rep=$('.rep'), pp=$('#pp'), son=$('.son'), barra=$('.barra'), tiempo=$('.tiempo');
  const fmt=s=>{ s=Math.max(0,Math.floor(s||0)); return Math.floor(s/60)+':'+String(s%60).padStart(2,'0'); };
  let yt=null, sonando=false, mudo=false, api=null, pausados=[];
  const cargarApi=()=>api||(api=new Promise(r=>{ window.onYouTubeIframeAPIReady=r; const s=document.createElement('script'); s.src='https://www.youtube.com/iframe_api'; document.head.appendChild(s); }));
  const estado=s=>{ sonando=s; rep.classList.toggle('pausado',!s); pp.innerHTML=ico(s?'pausa':'play'); };
  const alCambiar=n=>{ if(n===1) estado(true); if(n===2||n===0) estado(false); };
  async function abrir(id){
    if(!id||sala.classList.contains('abierta')) return;
    sala.classList.add('abierta'); document.body.style.overflow='hidden';
    pausados=[...document.querySelectorAll('.panel video,.cinta video')].filter(v=>!v.paused); pausados.forEach(v=>v.pause());
    if(innerWidth<=900) try{ sala.requestFullscreen&&sala.requestFullscreen().then(()=>screen.orientation&&screen.orientation.lock&&screen.orientation.lock('landscape').catch(()=>{})).catch(()=>{}); }catch(e){}
    await cargarApi(); if(!sala.classList.contains('abierta')) return;
    if(yt){ if(!(yt.getVideoData&&yt.getVideoData().video_id===id&&[1,3].includes(yt.getPlayerState()))) yt.loadVideoById(id); return; }
    const nuevo=new YT.Player('yt',{host:'https://www.youtube-nocookie.com',videoId:id,
      playerVars:{autoplay:1,controls:0,rel:0,playsinline:1,modestbranding:1,iv_load_policy:3,disablekb:1,fs:0},
      events:{onReady:()=>{ yt=nuevo; if(!sala.classList.contains('abierta')) nuevo.stopVideo(); },onStateChange:e=>alCambiar(e.data)}});
  }
  function cerrar(){
    if(!sala.classList.contains('abierta')) return;
    try{ document.fullscreenElement&&document.exitFullscreen(); }catch(e){}
    yt&&yt.stopVideo&&yt.stopVideo(); estado(false); sala.classList.remove('abierta'); document.body.style.overflow='';
    pausados.forEach(v=>v.play().catch(()=>{})); pausados=[];
  }
  const alternar=()=>{ if(yt&&yt.playVideo) sonando?yt.pauseVideo():yt.playVideo(); };
  pp.onclick=alternar; $('.tapa').onclick=alternar; $('#cerrar').onclick=cerrar;
  son.onclick=()=>{ if(!yt) return; mudo=!mudo; mudo?yt.mute():yt.unMute(); son.innerHTML=parlante(mudo); };
  barra.onclick=e=>{ if(!yt||!yt.getDuration) return; const r=barra.getBoundingClientRect(); yt.seekTo((e.clientX-r.left)/r.width*yt.getDuration(),true); };
  setInterval(()=>{ if(!yt||!yt.getDuration||!sala.classList.contains('abierta')) return; const t=yt.getCurrentTime(), d=yt.getDuration(); if(d){ barra.firstElementChild.style.width=(t/d*100)+'%'; tiempo.textContent=fmt(t)+' / '+fmt(d); } },400);
  addEventListener('keydown',e=>{ if(e.key==='Escape') cerrar(); });
  botones.forEach(b=>{
    b.addEventListener('pointerenter',cargarApi,{once:true});
    b.addEventListener('click',e=>{ const id=YT_DE[clave(b)]; if(!id||e.metaKey||e.ctrlKey) return; e.preventDefault(); e.stopPropagation(); abrir(id); });
  });

  /* iPhone: el toque tiene que caer sobre el propio reproductor (ver toque.js); se ubica sobre el icono del cuadro que está a la vista */
  if(window.armarToque&&matchMedia('(hover:none) and (pointer:coarse)').matches){
    const zonas=botones.map(b=>{ const z=document.createElement('span'); z.className='zona-play'; z.setAttribute('aria-hidden','true'); b.closest('.panel').appendChild(z); return z; });
    let k=0; const elegir=()=>{ let m=1e9; zonas.forEach((z,i)=>{ const r=z.getBoundingClientRect(), d=Math.abs(r.top+r.height/2-innerHeight/2); if(d<m){ m=d; k=i; } }); };
    const armar=()=>{ cargarApi(); elegir(); setInterval(()=>{ if(!sala.classList.contains('abierta')) elegir(); },250);
      armarToque({sala,rep,blanco:()=>zonas[k],id:()=>YT_DE[clave(botones[k])]||null,listo:p=>{yt=p},estado:alCambiar,abrir:()=>abrir(YT_DE[clave(botones[k])])}); };
    document.readyState==='complete'?armar():addEventListener('load',armar);
  }
})();

/* La frase sobre el reel se teclea al llegar, como los textos de la portada de The Session, queda 4 s, se borra y a los 5 s vuelve a escribirse, en bucle */
(async function(){
  const h=document.querySelector('.presenta'); if(!h||matchMedia('(prefers-reduced-motion:reduce)').matches) return;
  const lineas=h.innerHTML.split(/<br\s*\/?>/i).map(s=>{ const d=document.createElement('i'); d.innerHTML=s; return d.textContent; }), t=lineas.join('\n');
  h.setAttribute('aria-label',lineas.join(' ')); h.style.whiteSpace='pre';
  const ya=document.createElement('span'), caret=document.createElement('i'), falta=document.createElement('span');
  caret.className='caret'; falta.className='falta'; falta.textContent=t; h.replaceChildren(ya,caret,falta);
  const espera=ms=>new Promise(r=>setTimeout(r,ms));
  const pon=c=>{ ya.textContent=t.slice(0,c); falta.textContent=t.slice(c); };
  await espera(900);
  for(;;){
    for(let c=1;c<=t.length;c++){ pon(c); const ch=t[c-1]; await espera(ch==='\n'?380:/[.,:]/.test(ch)?220:34+Math.random()*40); }
    await espera(4000);
    for(let c=t.length-1;c>=0;c--){ pon(c); await espera(16); }
    await espera(5000);
  }
})();
