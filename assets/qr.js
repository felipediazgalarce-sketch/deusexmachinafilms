/* Codigo QR para compartir el sitio: no se ve. Dos dedos sostenidos medio segundo
   en el celular, ctrl/cmd + shift + Q en el computador. Apunta a la pagina (y a la obra) que se esta viendo. */
(function(){
  var css='.qr-capa{position:fixed;inset:0;z-index:99999;display:none;align-items:center;justify-content:center;background:rgba(10,10,10,.94);-webkit-backdrop-filter:blur(7px);backdrop-filter:blur(7px);cursor:pointer}'+
    '.qr-capa.visible{display:flex}.qr-caja{display:flex;flex-direction:column;align-items:center;gap:18px;padding:24px}'+
    '.qr-panel{background:#fff;padding:20px;line-height:0}.qr-panel img{display:block;width:min(64vmin,330px);height:auto;image-rendering:pixelated}'+
    '.qr-pie{font-family:inherit;font-size:11px;letter-spacing:.2em;color:#0aa1b8;text-align:center;word-break:break-all}';
  function ruta(){ return location.pathname.replace(/\.html$/,'').replace(/^\/+|\/+$/g,''); }
  function corte(){ var t=ruta(); return t ? t.replace(/\//g,'-') : 'home'; }
  function ancla(){ return location.hash.replace(/^#/,'').replace(/[^\w-]/g,''); }
  var capa, img, pie, reloj=null, oculta;
  function crear(){
    var st=document.createElement('style'); st.textContent=css; document.head.appendChild(st);
    capa=document.createElement('div'); capa.className='qr-capa';
    capa.innerHTML='<div class="qr-caja"><div class="qr-panel"><img alt=""></div><div class="qr-pie"></div></div>';
    img=capa.querySelector('img'); pie=capa.querySelector('.qr-pie');
    capa.addEventListener('click',cerrar);
    document.body.appendChild(capa);
  }
  function abrir(){
    if(!capa) crear();
    var a=ancla(), base='/img/qr/'+corte();
    img.onerror=function(){ img.onerror=null; img.src=base+'.png?v=2'; pie.textContent='deusexmachinafilms.art'+location.pathname.replace(/\/+$/,''); };
    img.src=a ? base+'--'+a+'.png?v=2' : base+'.png?v=2';
    pie.textContent='deusexmachinafilms.art'+(a?location.pathname+'#'+a:location.pathname.replace(/\/+$/,''));
    capa.classList.add('visible');
    clearTimeout(oculta); oculta=setTimeout(cerrar,45000);
  }
  function cerrar(){ if(capa) capa.classList.remove('visible'); clearTimeout(oculta); }
  document.addEventListener('touchstart',function(e){
    if(e.touches.length!==2){ clearTimeout(reloj); reloj=null; return; }
    clearTimeout(reloj); reloj=setTimeout(function(){ reloj=null; abrir(); },450);
  },{passive:true});
  ['touchend','touchcancel','touchmove'].forEach(function(ev){ document.addEventListener(ev,function(){ clearTimeout(reloj); reloj=null; },{passive:true}); });
  document.addEventListener('keydown',function(e){
    if((e.ctrlKey||e.metaKey)&&e.shiftKey&&(e.key==='Q'||e.key==='q')){ e.preventDefault(); abrir(); }
    else if(e.key==='Escape') cerrar();
  });
})();
