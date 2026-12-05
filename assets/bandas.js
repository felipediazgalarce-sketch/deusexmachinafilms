/* Dos bandas que corren en direcciones alternadas, con todas las portadas reproduciéndose (4,5 s en bucle).
   Se detienen con el cursor sobre una obra; sobre ella, la rueda o el trackpad las mueven a izquierda y derecha;
   en el celular se arrastran con el dedo. Las obras se reparten mezcladas: una a cada banda, por turno. */
/* Celular (pantalla táctil): la banda usa el desplazamiento nativo del teléfono, con inercia,
   y avanza sola; se detiene mientras el dedo la toca y retoma 1,5 s después de soltarla.
   caja: elemento cuyo contenido está duplicado (la mitad del ancho es una vuelta completa). */
window.autoDeslizar=function(caja,dir,vel){
  if(!document.getElementById('desliza-css')){ const st=document.createElement('style'); st.id='desliza-css';
    st.textContent='.desliza-nativo{overflow-x:auto!important;overflow-y:hidden;-webkit-overflow-scrolling:touch;scrollbar-width:none;overscroll-behavior-x:contain}.desliza-nativo::-webkit-scrollbar{display:none}.desliza-nativo>*{touch-action:auto!important;transform:none!important}';
    document.head.appendChild(st); }
  caja.classList.add('desliza-nativo');
  let m=caja.scrollWidth/2, pos=dir>0?m:0, tocando=false, quieto=0, propio=-1, antes=performance.now();
  const medir=()=>{ m=caja.scrollWidth/2; }; addEventListener('resize',medir); addEventListener('load',medir);
  caja.scrollLeft=pos; propio=caja.scrollLeft;
  caja.addEventListener('touchstart',()=>{ tocando=true; },{passive:true});
  const fin=()=>{ tocando=false; quieto=performance.now()+1500; };
  caja.addEventListener('touchend',fin,{passive:true}); caja.addEventListener('touchcancel',fin,{passive:true});
  caja.addEventListener('scroll',()=>{ if(Math.abs(caja.scrollLeft-propio)>1.5){ pos=caja.scrollLeft; if(!tocando) quieto=performance.now()+1500; } },{passive:true});
  (function paso(t){ const dt=Math.min(.05,Math.max(0,(t-antes)/1000)); antes=t;
    if(!tocando&&t>quieto&&m>0){
      if(pos>=m) pos-=m; else if(pos<=0) pos+=m;
      pos-=dir*vel*dt; caja.scrollLeft=pos; propio=caja.scrollLeft;
    }
    requestAnimationFrame(paso); })(antes);
};
const TACTIL=matchMedia('(hover:none) and (pointer:coarse)').matches;
window.crearBandas=function(cont,items,opc){
  opc=opc||{};
  const BUCLE=99, N=2, VEL=opc.vel||22;
  const bandas=[[],[]]; items.forEach((it,i)=>bandas[i%N].push(it));
  const ficha=it=>`<a href="${it.href}" class="obra-b${it.vertical?' vertical':''}"><span class="cuadro"><video muted playsinline loop preload="metadata" data-bucle="${it.bucle||BUCLE}" poster="${it.poster||''}" src="${it.src}"></video></span><span class="titulo-b"><b>${it.titulo}</b>${it.sub?`<small>${it.sub}</small>`:''}</span></a>`;
  cont.innerHTML=bandas.map((b,k)=>`<div class="banda" data-k="${k}"><div class="pista-b">${b.map(ficha).join('')}</div></div>`).join('');
  const vids=[];
  const io=new IntersectionObserver(es=>es.forEach(e=>{ const v=e.target; if(e.isIntersecting){ v.preload='auto'; v.play().catch(()=>{}); } else v.pause(); }),{rootMargin:'0px 200px'});
  function prepararVideo(v){ v.muted=true; v.addEventListener('timeupdate',()=>{ if(v.currentTime>=+v.dataset.bucle) v.currentTime=0; }); io.observe(v); vids.push(v); }
  [...cont.querySelectorAll('.banda')].forEach((banda,k)=>{
    const p=banda.querySelector('.pista-b'), base=p.innerHTML, dir=k%2===0?-1:1;
    /* Se repite hasta cubrir más que el ancho de la pantalla, y luego se duplica para el bucle sin costura */
    let rep=base, veces=1; p.innerHTML=rep;
    while(p.scrollWidth<innerWidth*1.3&&veces<8){ rep+=base; veces++; p.innerHTML=rep; }
    p.innerHTML=rep+rep;
    p.querySelectorAll('video').forEach(prepararVideo);
    if(TACTIL){ autoDeslizar(banda,dir,VEL); return; }
    let m=p.scrollWidth/2, x=dir>0?-m:0, antes=performance.now(), sobre=false, arr=null, movido=false, pendiente=0, raton=null;
    const medir=()=>{ m=p.scrollWidth/2; }; addEventListener('resize',medir); p.querySelectorAll('video').forEach(v=>v.addEventListener('loadedmetadata',medir));
    const poner=()=>{ if(m>0){ x%=m; if(x>0) x-=m; } p.style.transform=`translate3d(${x.toFixed(2)}px,0,0)`; };
    function paso(t){ const dt=Math.min(.05,(t-antes)/1000); antes=t;
      if(raton){ const el=document.elementFromPoint(raton[0],raton[1]); sobre=!!(el&&el.closest('a')&&p.contains(el)); }
      if(!sobre&&!arr) x+=dir*VEL*dt;
      if(Math.abs(pendiente)>.1){ let d=pendiente*Math.min(.2,dt*9); d=Math.max(-22,Math.min(22,d)); x-=d; pendiente-=d; } else pendiente=0;
      poner(); requestAnimationFrame(paso); }
    requestAnimationFrame(paso);
    p.addEventListener('mousemove',e=>{ raton=[e.clientX,e.clientY]; });
    p.addEventListener('mouseleave',()=>{ raton=null; sobre=false; });
    p.addEventListener('wheel',e=>{ if(!e.target.closest('a')) return; e.preventDefault();
      const d=Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY; pendiente+=d*(e.deltaMode===1?30:1.4); },{passive:false});
    p.addEventListener('pointerdown',e=>{ if(e.pointerType==='mouse') return; arr={x:e.clientX,x0:x}; movido=false; });
    p.addEventListener('pointermove',e=>{ if(!arr) return; const dx=e.clientX-arr.x; if(Math.abs(dx)>6) movido=true; x=arr.x0+dx; poner(); });
    const soltar=()=>{ arr=null; }; p.addEventListener('pointerup',soltar); p.addEventListener('pointercancel',soltar);
    p.addEventListener('click',e=>{ if(movido){ e.preventDefault(); e.stopPropagation(); movido=false; } },true);
  });
  return { pausar(){ vids.forEach(v=>{ io.unobserve(v); v.pause(); }); }, seguir(){ vids.forEach(v=>io.observe(v)); } };
};
