"""Página propia de cada obra (cortos, videoclips y artes escénicas), con todo el texto escrito en el HTML (EN, ES, DE).
Cortos: datos de assets/**/short-films.json. Videoclips y artes escénicas: datos de la lista V de cada sección.
Los proyectos de Coming Soon ya tienen página propia (work-in-progress/*.html).
Uso: python3 _herramientas/generar_ficha.py"""
import re, json, html, pathlib, subprocess, urllib.parse
R = pathlib.Path(__file__).resolve().parent.parent
WEB = 'https://deusexmachinafilms.art'
PELIS = {'perspectiva': dict(
    slug='la-perspectiva-del-encuentro', clip='/assets/clips/perspectiva-v2.mp4', poster='/assets/portadas/perspectiva.jpg',
    r='1.3333', compartir='/img/perspectiva.jpg', dur='PT8M21S', anio='2026', trailer_fecha='2026-10-14',
    festivales={'en': ('Festivals', 'World premiere: 6th MAGMA Contemporary Dance Festival, Melipeuco, Chile, 18 October 2026'),
                'es': ('Festivales', 'Estreno mundial: MAGMA, 6° Festival de Danza Contemporánea, Melipeuco, Chile, 18 de octubre de 2026'),
                'de': ('Festivals', 'Weltpremiere: MAGMA, 6. Festival für zeitgenössischen Tanz, Melipeuco, Chile, 18. Oktober 2026')},
    desc={'en': 'The Perspective of Encounter (2026, 8:21), an essay documentary by Felipe Díaz Galarce with the Chilean contemporary dance company mundomoebio, filmed in Beijing and Shanghai. Synopsis, credits and trailer.',
          'es': 'La perspectiva del encuentro (2026, 8:21), ensayo documental de Felipe Díaz Galarce con la compañía chilena de danza contemporánea mundomoebio, filmado en Beijing y Shanghái. Sinopsis, créditos y tráiler.',
          'de': 'Die Perspektive der Begegnung (2026, 8:21), ein Essay-Dokumentarfilm von Felipe Díaz Galarce mit der chilenischen zeitgenössischen Tanzkompanie mundomoebio, gedreht in Peking und Shanghai. Synopsis, Credits und Trailer.'})}
FD, HD = 'Felipe Díaz Galarce', 'Heidi Duckler'
def peli(slug, img, dur, anio, fecha, director, **k):
    return dict(dict(slug=slug, clip=f'/video/home/{img}.mp4', poster=f'/img/{img}.jpg', r='1.7778', compartir=f'/img/{img}.jpg', dur=dur, anio=anio, trailer_fecha=fecha, director=director), **k)
PELIS['perspectiva'].update(director=[FD], autor=['Rocío Rivera Marchevsky'], musica=['Claudio Clavija'])
PELIS.update({
    'corazon': peli('el-corazon-no-es-una-bomba', 'corazon', 'PT14M44S', '2025', '2025-11-27', [FD], autor=[FD], clip='/assets/clips/corazon-v5.mp4'),
    'morar': peli('morar', 'morar', 'PT7M53S', '2023', '2026-12-20', [FD], musica=['Elías André'], clip='/assets/clips/morar-6s.mp4'),
    'ahora-somos-nosotres': peli('ahora-somos-nosotres', 'nosotres', 'PT9M56S', '2022', '2023-02-14', [HD]),
    'ecdisis-licuar': peli('ecdisis-licuar', 'licuar', 'PT9M19S', '2021', '2025-03-03', [], clip='/assets/clips/licuar-6s.mp4'),
    'escape': peli('escape', 'escape', 'PT14M18S', '2020', '2025-01-09', [HD]),
    'pandora': peli('misoginia-pandora', 'pandora', 'PT4M46S', '2018', '2025-03-03', [FD], franjas=True),
    'eva': peli('misoginia-eva', 'eva', 'PT4M41S', '2016', '2016-01-20', [FD, 'Wayra Galland Carbo']),
})
def obra(slug, fecha, img, clip, **k): return dict(dict(slug=slug, trailer_fecha=fecha, poster=f'/img/{img}.jpg', compartir=f'/img/{img}.jpg', clip=clip, r='1.7778'), **k)
MUSICA = {
    'oliver': obra('mystery', '2025-03-10', 'oliver', '/video/home/oliver.mp4', dur='PT3M28S'),
    'sol': obra('ni-un-dia-mas', '2025-04-22', 'sol', '/assets/clips/sol-v2.mp4', dur='PT4M50S'),
    'ivolier': obra('cruza-mis-cielos', '2025-03-03', 'cruza', '/video/home/cruza.mp4', dur='PT5M7S'),
    'elias-andre': obra('bueno-pa-la-miel', '2025-03-03', 'miel', '/video/home/miel.mp4', dur='PT2M30S'),
    'al-aire': obra('al-aire-el-rio', '2025-03-03', 'alaire', '/assets/clips/alaire-v3.mp4', dur='PT7M31S'),
    'ramato': obra('ramato', '2025-03-03', 'ramato', '/video/home/ramato.mp4', dur='PT4M5S'),
    'emmanuel-bermedo': obra('la-isla-de-la-fantasia', '2023-11-24', 'cine-emmanuel-bermedo', '/video/home/bermedo.mp4', dur='PT2M42S')}
ARTES = {i: obra(i, f, 'cine-' + i, f'/video/home/{i}.mp4') for i, f in {
    'tibia': None, 'paisaje-loa': '2026-02-24', 'membrana': None, 'artidanza-2024': '2026-06-29', 'ecdisis-25': '2025-03-03', 'al-caer-la-noche': '2023-04-23',
    'artidanza': '2025-03-03', 'pequenas-sessoes': '2025-03-03', 'fase0': '2022-04-23', 'interrupted-story': '2025-03-03'}.items()}
ARTES['tibia']['clip'] = '/assets/artes/tibia-portada.mp4'; ARTES['membrana']['clip'] = '/assets/artes/membrana-portada.mp4'
SECCIONES = {'short-films': PELIS, 'music-video': MUSICA, 'collaborations': ARTES}
CLASE = {'music-video': {'en': 'music video by', 'es': 'videoclip de', 'de': 'Musikvideo von'}}
JS = '''const t=require('fs').readFileSync(0,'utf8');const i=t.indexOf('[',t.search(/const V=\\[/));let n=0,j=i,q=null;
for(;j<t.length;j++){const c=t[j];if(q){if(c==='\\\\')j++;else if(c===q)q=null;continue;}if("'\\"`".includes(c))q=c;else if(c==='[')n++;else if(c===']'&&--n===0)break;}
console.log(JSON.stringify(eval(t.slice(i,j+1))));'''
CACHE = {}
def datos_de(sec, pre, base):
    if sec == 'short-films': return json.loads((R / 'assets' / pre / 'short-films.json').read_text(encoding='utf-8'))
    if (sec, pre) not in CACHE:
        V = json.loads(subprocess.run(['node', '-e', JS], input=base, capture_output=True, text=True, check=True).stdout)
        raiz = lambda s: s and re.sub(r'^(\.\./)+', '/', s)
        CACHE[sec, pre] = [dict(id=v['id'], titulo=v['titulo'], original=v.get('alt') or v.get('original') or '', tipo=v.get('tipo', ''), genero=v.get('artista') or v.get('genero') or '',
            ficha=v['datos'], sinopsis=v.get('sinopsis', []), creditos=v['cred'], laureles=[dict(png=x[0], label=x[1], verde=len(x) > 2) for x in v.get('lau', [])],
            yt=v.get('yt'), vimeo=v.get('vimeo'), local=raiz(v.get('local')), teaser=raiz(v.get('teaser')), teaserPortada=raiz(v.get('teaserPortada'))) for v in V]
    return CACHE[sec, pre]
FEST = {'en': 'Festivals', 'es': 'Festivales', 'de': 'Festivals'}
PEDIR = {'en': ('To watch the full film, write to us:', 'Full film'), 'es': ('Para ver la película completa, escríbenos:', 'Película completa'), 'de': None}
e = lambda s: html.escape(s, quote=False)
ea = lambda s: html.escape(s, quote=True)

def medidas(f):
    b = f.read_bytes(); i = 2
    while True:  # tamaño de un JPG, leído de su cabecera
        m, n = b[i + 1], int.from_bytes(b[i + 2:i + 4], 'big')
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC): return int.from_bytes(b[i + 7:i + 9], 'big'), int.from_bytes(b[i + 5:i + 7], 'big')
        i += 2 + n

def ficha(sec, pid, l):
    P = SECCIONES[sec][pid]; corto = sec == 'short-films'; pre = '' if l == 'en' else l + '/'
    base = (R / pre / 'short-films/index.html').read_text(encoding='utf-8')
    propia = (R / pre / sec / 'index.html').read_text(encoding='utf-8')  # menú, título y textos de su sección
    d = next(o for o in datos_de(sec, pre, propia) if o['id'] == pid)
    ramas = json.loads((R / 'assets/laureles/ramas.json').read_text())
    prop = json.loads((R / 'assets/laureles/proporciones.json').read_text())
    url = lambda k: f"{WEB}/{'' if k == 'en' else k + '/'}{sec}/{P['slug']}/"
    anio = d['ficha'][0]
    pedir, asunto = PEDIR[l] or re.search(r'<p class="pedir">(.*?) <a href="mailto:[^"]*?encodeURIComponent\(\'(.*?) — ', base).groups()
    datos = [re.sub(r'^(Duration|Duración|Dauer):\s*', '', x) for x in d['ficha']]
    genero = d['genero'] if not corto else next((x for x in datos if re.search(r'(?i)documenta|dokumenta|video ?dan|videotan|essay|ensayo', x)), '')
    lau = ''
    for x in d['laureles']:
        n = x['png']; r = 212/80 if n == 'magma-2026' else prop.get(n, 1.5); H = min(140, round(80 / ramas.get(n, .95)))
        w = 212 if n == 'magma-2026' else min(140, round(54 * r))
        lau += f'<i class="laurel{" premio" if x["verde"] else ""}" role="img" aria-label="{ea(x["label"])}" title="{ea(x["label"])}" data-w="{w}" style="--src:url(/assets/laureles/{n}.png);height:{H}px;width:{round(H*r)}px;max-width:none"></i>'
    cred = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in d['creditos'])
    if 'festivales' in P: fest = e(P['festivales'][l][1])
    else:  # premios primero; a las selecciones se les quita el rótulo repetido
        ls = [(x['verde'], re.sub(r'\s+—\s+(?=\d{4}$)', ' · ', x['label'])) for x in sorted(d['laureles'], key=lambda x: not x['verde'])]
        rot = re.compile(r'^(Official Selection|Selección Oficial|Offizielle Auswahl)\s*(—\s*)?')
        fest = '<br>'.join(e(rot.sub('', n)) for _, n in ls)
    if fest: cred = f'<div class="fest"><dt>{FEST[l]}</dt><dd>{fest}</dd></div>' + cred
    corta = lambda s, n: s if len(s) <= n else s[:n].rsplit(' ', 1)[0].rstrip(' ,;:.') + '…'
    if not corto:
        desc = f"{d['titulo']} ({anio}), {CLASE[sec][l]} {d['genero']}. {', '.join(datos[1:]) + '. ' if datos[1:] else ''}dEUS eX mACHINA films." if sec in CLASE else f"{d['titulo']} ({anio}). {d['genero']}. {', '.join(datos[1:])}. " + (d['sinopsis'][0] if d['sinopsis'] else 'dEUS eX mACHINA films.')
        desc = corta(desc, 200)
    else: desc = P['desc'][l] if 'desc' in P else corta(f"{d['titulo']} ({P['anio']}, {datos[1]}). {d['sinopsis'][0]}", 200)

    resumen = d['sinopsis'][0] if d['sinopsis'] else desc
    # --- cabecera del documento
    css = re.search(r'<style>\n(.*?)</style>', propia if sec == 'collaborations' else base, re.S)[1].replace('../assets/', '/assets/')
    css = css.replace('.sobre-datos h2{', '.sobre-datos h1{').replace('.top h1', '.top .seccion')
    css += '@media (max-width:900px){.play-movil{top:calc(100vw/%s/2)}}\n' % P['r']
    if sec == 'music-video': css += '.telon{background:var(--verde)}.telon .logo{color:var(--negro)}\n'  # telón de su sección
    extra = '<style>@media(max-width:700px){.top .seccion{font-size:min(48px,11vw)!important}}</style>\n' if l != 'en' else ''
    titulo = f"{d['titulo']} ({anio}) — dEUS eX mACHINA films"
    persona = lambda n: {'@type': 'Person', 'name': n}
    org = {'@type': 'Organization', 'name': 'dEUS eX mACHINA films', 'url': WEB + '/'}
    if corto:
        ld = {'@context': 'https://schema.org', '@type': 'Movie', 'name': d['titulo'], 'url': url(l), 'image': WEB + P['compartir'],
              'description': ' '.join(d['sinopsis']), 'dateCreated': P['anio'], 'duration': P['dur'],
              'countryOfOrigin': {'@type': 'Country', 'name': 'Chile'}, 'productionCompany': org}
        if d['original'] and d['original'] != d['titulo']: ld['alternateName'] = d['original']
        if genero: ld['genre'] = genero
        for campo, clave in (('director', 'director'), ('author', 'autor'), ('musicBy', 'musica')):
            if P.get(clave): ld[campo] = [persona(n) for n in P[clave]]
    es_trailer = bool(re.match(r'(?i)tr[aá]iler|teaser', d['tipo']))
    v = {'@type': 'VideoObject', 'name': d['titulo'] + (' — ' + d['tipo'] if es_trailer else ''), 'description': resumen, 'thumbnailUrl': WEB + P['compartir'], 'uploadDate': P['trailer_fecha'] or subprocess.run(['git', 'log', '--diff-filter=A', '--format=%cs', '--', (d['local'] or '').lstrip('/')], cwd=R, capture_output=True, text=True).stdout.split()[-1]}
    if d.get('yt'): v['embedUrl'] = 'https://www.youtube.com/embed/' + d['yt']
    elif d.get('vimeo'): v['embedUrl'] = 'https://player.vimeo.com/video/' + str(d['vimeo'])
    else: v['contentUrl'] = WEB + d['local']
    if corto: ld['trailer' if es_trailer else 'video'] = v
    else:
        if P.get('dur'): v['duration'] = P['dur']
        ld = {'@context': 'https://schema.org', **v, 'name': d['titulo'] + (f" — {d['genero']}" if sec == 'music-video' else ''), 'url': url(l), 'publisher': org}
    ancho, alto = medidas(R / P['compartir'].lstrip('/'))
    loc = {'en': 'en_GB', 'es': 'es_CL', 'de': 'de_AT'}[l]
    head = f'''<!doctype html>
<html lang="{l}"{'' if l == 'en' else f' data-version="{l}"'}>
<head>
<meta charset="utf-8">
<meta name="color-scheme" content="only light">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(titulo)}</title>
<meta name="description" content="{ea(desc)}">
<link rel="canonical" href="{url(l)}">
''' + ''.join(f'<link rel="alternate" hreflang="{h}" href="{url(k)}">\n' for h, k in (('en', 'en'), ('es', 'es'), ('de', 'de'), ('x-default', 'en'))) + f'''<meta property="og:type" content="{'video.movie' if corto else 'video.other'}">
<meta property="og:site_name" content="dEUS eX mACHINA films">
<meta property="og:title" content="{ea(d['titulo'] + (" — " + genero if sec == "music-video" else ""))}">
<meta property="og:description" content="{ea(corta(resumen, 200))}">
<meta property="og:url" content="{url(l)}">
<meta property="og:locale" content="{loc}">
<meta property="og:image" content="{WEB}{P['compartir']}">
<meta property="og:image:width" content="{ancho}">
<meta property="og:image:height" content="{alto}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta name="theme-color" content="#0aa1b8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Jost:wght@200;300;400;500&family=Caveat:wght@600&display=swap" rel="stylesheet">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>
{css}</style>
{extra}<link rel="stylesheet" href="/assets/iconos.css?v=1">
<link rel="stylesheet" href="/assets/comun.css?v=1">
</head>
'''
    # --- menú, igual al de Cortometrajes, un nivel más adentro
    cab = re.search(r'<body>.*?</nav>\s*(?=<main>)', propia, re.S)[0]
    cab = re.sub(r'href="\.\./', f'href="/{pre}', cab)
    for k in ('en', 'es', 'de'):
        q = '' if k == 'en' else k + '/'
        cab = cab.replace(f'<a href="/{q}{sec}/" lang="{k}">', f'<a href="/{q}{sec}/{P["slug"]}/" lang="{k}">')
    seccion = re.search(r'<section class="top"><h1>(?:<a [^>]*>)?(.*?)</', propia)[1]
    sala = re.search(r'<span class="cursor-play".*?(?=<script src)', propia, re.S)[0]
    sala = sala.replace('<p class="quien" id="quien"></p>', f'<p class="quien" id="quien"><b>{e(d["titulo"])}</b>{e(genero) if sec == "music-video" else datos[0]}</p>')
    son = re.search(r"const SON_SI=.*?;\n", base, re.S)[0]
    mail = f"mailto:info@deusexmachinafilms.art?subject={urllib.parse.quote(asunto + ' — ' + d['titulo'])}"
    cuerpo = f'''{cab}<main>
  <section class="top"><p class="seccion"><a href="/{pre}{sec}/">{seccion}</a></p></section>
  <div class="obra">
  <section class="portada{' con-teaser' if d.get('teaser') else ''}" id="portada">
    <div class="marco{' franjas' if P.get('franjas') else ''}" style="--r:{P['r']}">
      <img id="portada-img" src="{P['poster']}" alt="{ea(d['titulo'])}">
      <video class="movil" id="movil" muted loop playsinline autoplay preload="auto" aria-hidden="true" src="{P['clip']}"></video>
      <div class="sobre-datos" id="ficha"><div class="izq">{f'<p class="artista">{e(genero)}</p>' if genero else ''}<h1>{e(d['titulo'])}</h1>{f'<p class="alt">{e(d["original"])}</p>' if d['original'] and d['original'] != d['titulo'] else ''}
        <div class="datos">{''.join(f'<span>{e(x)}</span>' for x in datos if x != genero)}</div></div></div>
      <span class="play-movil"><i class="ico ico-play" aria-hidden="true"></i></span>
    </div>{f'<div class="teaser-lado" id="teaser-lado"><video muted loop playsinline autoplay preload="auto" aria-hidden="true" src="{d["teaserPortada"] or d["teaser"]}"></video><span class="rotulo-t">Teaser</span></div>' if d.get('teaser') else ''}
  </section>
  <section class="sinopsis" id="sinopsis">
{chr(10).join(f'    <p>{e(x)}</p>' for x in d['sinopsis'])}
{f'    <p class="pedir">{e(pedir)} <a href="{mail}">info@deusexmachinafilms.art</a></p>' + chr(10) if corto and es_trailer else ''}    {f'<div class="laureles">{lau}</div>' if lau else ''}
    <dl class="creditos">{cred}</dl>
  </section>
  </div>
</main>

{sala}<script src="/assets/toque.js?v=2"></script>
<script>
{son}window.PELICULA={json.dumps({k: d[k] for k in ('yt', 'vimeo', 'local', 'teaser') if d.get(k)})};
</script>
<script src="/assets/ficha.js?v=3"></script>
<script src="/assets/qr.js?v=1"></script>
<script src="/assets/menu.js?v=3"></script>
<script src="/assets/laureles-movil.js?v=3"></script>
</body>
</html>
'''
    out = R / pre / sec / P['slug'] / 'index.html'; out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(head + cuerpo, encoding='utf-8')
    # código QR de la página (gesto de dos dedos)
    import segno
    segno.make(url(l).rstrip('/'), error='m').save(str(R / 'img/qr' / f"{(pre + sec + '-' + P['slug']).replace('/', '-')}.png"), scale=10, border=0)
    print('hecha', out.relative_to(R))

def enlazar():
    """Portada, listas y mapa del sitio apuntan a las páginas nuevas; los enlaces antiguos #obra también llevan a ellas."""
    lit = lambda S: 'const PAGINA={' + ','.join(f"'{i}':'{P['slug']}/'" for i, P in S.items()) + '};'
    todas = {i: P for S in SECCIONES.values() for i, P in S.items()}
    for pre in ('', 'es/', 'de/'):
        p = R / pre / 'index.html'; t = p.read_text(encoding='utf-8')
        for sec, S in SECCIONES.items():
            for i, P in S.items(): t = t.replace(f'href="{sec}/#{i}"', f'href="{sec}/{P["slug"]}/"')
        if 'const PAGINA=' not in t: t = t.replace("  const pagina={short:", "  const PAGINA={};\n  const pagina={short:", 1).replace("[k]}#${x[3]}\"", "[k]}${k==='wip'?x[3]+'.html':PAGINA[x[3]]}\"", 1)
        t = re.sub(r"const PAGINA=\{.*?\};", lambda m: lit(todas), t); p.write_text(t, encoding='utf-8')
        for sec, S in SECCIONES.items():
            p = R / pre / sec / 'index.html'; t = p.read_text(encoding='utf-8')
            if 'const PAGINA=' not in t:
                t = t.replace("(async function(){\n", "const PAGINA={};\nconst aPagina=()=>{ const u=PAGINA[location.hash.slice(1)]; if(u) location.replace(u); return !!u; };\naPagina();\n(async function(){\n", 1)
                if sec == 'collaborations':
                    t = t.replace("({href:'#'+v.id,", "({href:PAGINA[v.id]||'#'+v.id,", 1).replace("  function modo(){\n", "  function modo(){\n    if(aPagina()) return;\n", 1).replace("if(!a) return; e.preventDefault();", "if(!a||a.getAttribute('href')[0]!=='#') return; e.preventDefault();", 1)
                else:  # videoclips: el título de la portada elegida lleva a su página
                    t = t.replace("<h2>${v.titulo}</h2>", "<h2><a class=\"a-ficha\" href=\"${PAGINA[v.id]}\">${v.titulo}</a></h2>", 1).replace("portada.onclick=()=>actual>=0&&abrir(actual);", "portada.onclick=e=>{ if(!e.target.closest('a')&&actual>=0) abrir(actual); };", 1)
                    t = t.replace("</style>", ".sobre-datos .a-ficha{pointer-events:auto;cursor:pointer;transition:color .2s}.sobre-datos .a-ficha:hover{color:var(--verde-claro,var(--verde))}\n</style>", 1)
            t = re.sub(r"const PAGINA=\{.*?\};", lambda m: lit(S), t)
            for i, P in S.items(): t = t.replace(f'{sec}/#{i}"', f'{sec}/{P["slug"]}/"')
            p.write_text(t, encoding='utf-8')
    p = R / 'sitemap.xml'; t = p.read_text(encoding='utf-8')
    for sec, S in SECCIONES.items():
        for P in S.values():
            u = {k: f"{WEB}/{'' if k == 'en' else k + '/'}{sec}/{P['slug']}/" for k in ('en', 'es', 'de')}
            if u['en'] in t: continue
            alt = ''.join(f'<xhtml:link rel="alternate" hreflang="{k}" href="{v}"/>' for k, v in u.items())
            t = t.replace('</urlset>', ''.join(f'  <url><loc>{v}</loc>{alt}</url>\n' for v in u.values()) + '</urlset>')
    p.write_text(t, encoding='utf-8')

for sec in SECCIONES:
    for pid in SECCIONES[sec]:
        for l in ('en', 'es', 'de'): ficha(sec, pid, l)
enlazar()
