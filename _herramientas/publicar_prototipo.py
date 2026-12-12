#!/usr/bin/env python3
"""Publica el diseño nuevo (_prototipo/) en las URLs actuales del sitio.

Uso (desde la raiz del repo):  python3 _herramientas/publicar_prototipo.py

- Cada pagina del prototipo reemplaza a la pagina en ingles de su URL actual
  (portada -> /, performing-arts -> /collaborations/, coming-soon -> /work-in-progress/ ...).
- Conserva el <head> de SEO de la pagina publicada (descripcion, canonical, hreflang, JSON-LD).
- Copia a /assets/ los archivos propios del prototipo (clips, laureles, sesiones...).
- Quita la etiqueta "Prototype · not published" y el noindex.
Las versiones /es/ y /de/ no se tocan.
"""
import os, re, shutil, html

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(R, '_prototipo')
NOMBRE = 'dEUS eX mACHINA films'

PAGINAS = {  # prototipo -> carpeta publicada
    'portada.html': '',
    'short-films.html': 'short-films/',
    'music-video.html': 'music-video/',
    'performing-arts.html': 'collaborations/',
    'coming-soon.html': 'work-in-progress/',
    'the-session.html': 'the-session/',
    'about.html': 'about-us/',
}
PROYECTOS = {'blushes': 'Blushes on my Cheeks', 'helix': 'Helix Evolution', 'venus': 'Venus in Vitro', 'amateurs': 'Amateurs'}
DESTINO = {'portada': '', 'short-films': 'short-films/', 'music-video': 'music-video/', 'performing-arts': 'collaborations/',
           'coming-soon': 'work-in-progress/', 'the-session': 'the-session/', 'about': 'about-us/'}

def leer(p): return open(p, encoding='utf-8').read()
def escribir(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'w', encoding='utf-8').write(s)

def nombre(s):
    return s.replace('dEUSeXmACHINAfilms', NOMBRE).replace('dEUSeXmACHINA films', NOMBRE).replace('dEUSeXmACHINA', 'dEUS eX mACHINA')

def cabeza_publicada(carpeta):
    """Las etiquetas de SEO de la pagina que hoy esta publicada en esa carpeta."""
    s = leer(os.path.join(R, carpeta, 'index.html'))
    titulo = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    i = s.index('<meta name="description"'); j = s.index('</head>')
    meta = s[i:j]
    meta = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', meta)
    meta = re.sub(r'<link href="https://fonts\.googleapis\.com[^>]*>\s*', '', meta)
    meta = re.sub(r'<link rel="stylesheet" href="(\.\./)?style\.css[^>]*>\s*', '', meta)
    meta = re.sub(r'<script src="[^"]*"[^>]*></script>\s*', '', meta)
    meta = re.sub(r'<style>.*?</style>\s*', '', meta, flags=re.S)  # el estilo viene de la pagina nueva, no se acumula
    meta = meta.replace('#0d9488', '#0aa1b8')
    return nombre(titulo), nombre(meta)

def reescribir(s, profundo, aqui):
    """profundo: la pagina vive en una carpeta (un nivel). aqui: carpeta publicada de la pagina."""
    base = '../' if profundo else ''
    A = base + 'assets/'
    if not profundo:
        s = s.replace('../img/', 'img/').replace('../video/', 'video/').replace('../style.css', 'style.css')
    # archivos propios del prototipo -> /assets/
    s = re.sub(r'(?<=["\'`(])(clips|artes|laureles|session|portadas)/', lambda m: A + m.group(1) + '/', s)
    s = re.sub(r'(?<=["\'`(])(logo\.svg|toque\.js|bandas\.js|coming-soon-datos\.js|short-films\.json|reel-1080\.mp4|reel-movil\.mp4)', lambda m: A + m.group(1), s)
    # enlaces entre paginas
    def destino(n):
        d = DESTINO[n]
        if not profundo: return d or './'
        return '../' + d if d else '../'
    s = re.sub(r'coming-soon-(blushes|helix|venus|amateurs)\.html',
               lambda m: (m.group(1) + '.html') if aqui == 'work-in-progress/' else (base + 'work-in-progress/' + m.group(1) + '.html'), s)
    s = re.sub(r'\b(portada|short-films|music-video|performing-arts|coming-soon|the-session|about)\.html', lambda m: destino(m.group(1)), s)
    # enlaces armados en el codigo
    s = s.replace("({short:'short-films',music:'music-video',arts:'performing-arts',wip:'coming-soon'})[k]}.html#",
                  "({short:'short-films/',music:'music-video/',arts:'collaborations/',wip:'work-in-progress/'})[k]}#")
    s = s.replace("ver.href='coming-soon-'+P[k][0]+'.html';", "ver.href='" + base + "work-in-progress/'+P[k][0]+'.html';")
    s = s.replace("location.href=`coming-soon-${P[i].id}.html`", "location.href=`${P[i].id}.html`")
    # el telon de transicion: cualquier enlace interno
    s = re.sub(r'/\^\((?:portada|short-films)[^/]*?\\\.html/', r'/^(?!https?:|mailto:|tel:|#)/', s)
    return s

def limpiar(s):
    s = re.sub(r'<div[^>]*>Prototype · not published</div>\s*', '', s)
    s = re.sub(r'<meta name="robots" content="noindex">\s*', '', s)
    s = s.replace('#0d9488', '#0aa1b8')
    # el QR escondido (dos dedos sostenidos / ctrl+shift+Q), como en el sitio anterior
    if '/assets/qr.js' not in s:
        s = s.replace('</body>', '<script src="/assets/qr.js?v=1"></script>\n</body>', 1)
    if '/assets/menu.js' not in s:
        s = s.replace('</body>', '<script src="/assets/menu.js?v=2"></script>\n</body>', 1)
    if '/assets/laureles-movil.js' not in s:
        s = s.replace('</body>', '<script src="/assets/laureles-movil.js?v=2"></script>\n</body>', 1)
    # colores fijos: que el modo oscuro automatico del telefono no oscurezca las paginas claras
    if 'name="color-scheme"' not in s:
        s = s.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="color-scheme" content="only light">', 1)
    return s

def idiomas(s, carpeta):
    enl = f'<span class="idiomas"><a href="/{carpeta}" lang="en">EN</a> · <a href="/es/{carpeta}" lang="es">ES</a> · <a href="/de/{carpeta}" lang="de">DE</a></span>'
    return s.replace('<span class="idiomas">EN · ES · DE</span>', enl)

def poner_cabeza(s, titulo, meta):
    s = re.sub(r'<title>.*?</title>', '<title>' + titulo + '</title>', s, count=1, flags=re.S)
    return s.replace('</head>', meta + '</head>', 1)

def main():
    for f, carpeta in PAGINAS.items():
        s = leer(os.path.join(P, f))
        titulo, meta = cabeza_publicada(carpeta)
        if carpeta == 'work-in-progress/': titulo = 'Coming Soon — ' + NOMBRE
        s = limpiar(s)
        s = reescribir(s, carpeta != '', carpeta)
        s = idiomas(s, carpeta)
        # sin repetir etiquetas: ni duplicadas en lo publicado, ni las que la pagina nueva ya trae (About)
        lineas = []
        for l in meta.split('\n'):
            if l.strip() and (l in lineas or l in s): continue
            lineas.append(l)
        meta = '\n'.join(lineas)
        s = poner_cabeza(s, titulo, meta)
        escribir(os.path.join(R, carpeta, 'index.html'), s)
        print('ok', carpeta or '/')
    # paginas de cada proyecto en desarrollo
    plantilla = leer(os.path.join(P, '_plantilla-coming-soon-proyecto.html'))
    for pid, tit in PROYECTOS.items():
        s = plantilla.replace('__ID__', pid).replace('__TITULO__', tit)
        s = limpiar(s)
        s = reescribir(s, True, 'work-in-progress/')
        s = idiomas(s, 'work-in-progress/' + pid + '.html')
        url = f'https://deusexmachinafilms.art/work-in-progress/{pid}.html'
        meta = (f'<meta name="description" content="{html.escape(tit)}: a film in development by {NOMBRE}.">\n'
                f'<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">\n'
                f'<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n<meta name="theme-color" content="#0aa1b8">\n'
                f'<link rel="canonical" href="{url}">\n')
        s = s.replace('</head>', meta + '</head>', 1)
        escribir(os.path.join(R, 'work-in-progress', pid + '.html'), s)
        print('ok', 'work-in-progress/' + pid + '.html')
    # archivos propios -> /assets/
    D = os.path.join(R, 'assets')
    for d in ['laureles', 'session', 'portadas']:
        shutil.copytree(os.path.join(P, d), os.path.join(D, d), dirs_exist_ok=True)
    usados = set()
    todo = ''.join(leer(os.path.join(P, f)) for f in list(PAGINAS) + ['_plantilla-coming-soon-proyecto.html', 'coming-soon-datos.js'])
    for m in re.finditer(r'(clips|artes)/[A-Za-z0-9._-]+\.mp4', todo): usados.add(m.group(0))
    for u in sorted(usados):
        os.makedirs(os.path.join(D, os.path.dirname(u)), exist_ok=True); shutil.copy2(os.path.join(P, u), os.path.join(D, u))
    for f in ['logo.svg', 'qr.js', 'menu.js', 'laureles-movil.js', 'toque.js', 'bandas.js', 'coming-soon-datos.js', 'short-films.json', 'reel-1080.mp4', 'reel-movil.mp4']:
        shutil.copy2(os.path.join(P, f), os.path.join(D, f))
    # los datos de Coming Soon apuntan a /assets/ y a /img/
    cs = leer(os.path.join(D, 'coming-soon-datos.js'))
    cs = re.sub(r"(?<=['`])(clips)/", '../assets/clips/', cs)
    escribir(os.path.join(D, 'coming-soon-datos.js'), cs)
    print('assets:', len(usados), 'videos de clips/artes')

if __name__ == '__main__':
    main()
