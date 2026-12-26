"""Mejoras del informe del 22-12-2026 sobre las páginas publicadas (EN, ES, DE). Se puede correr varias veces."""
import re, subprocess, pathlib, html
R = pathlib.Path(__file__).resolve().parent.parent; WEB = 'https://deusexmachinafilms.art'
IMG = {'short-films': 'img/corazon.jpg', 'music-video': 'img/oliver.jpg', 'collaborations': 'img/cine-paisaje-loa.jpg', 'about-us': 'img/reel-poster.jpg',
       'work-in-progress': 'img/blushes.jpg', 'work-in-progress/blushes.html': 'img/blushes.jpg', 'work-in-progress/helix.html': 'img/helix.jpg',
       'work-in-progress/venus.html': 'img/venus.jpg', 'work-in-progress/amateurs.html': 'img/amateurs.jpg', 'the-session/nina-valdivia': 'img/session/p/nina.jpg'}
fs = [f for f in subprocess.check_output(['git', 'ls-files', '*.html'], cwd=R, text=True).split() if not f.startswith(('_', 'archivo', 'google', 'fotografie'))]
for f in fs:
    p = R / f; t = o = p.read_text(encoding='utf-8'); l = f[:2] if f[:3] in ('es/', 'de/') else 'en'
    clave = re.sub(r'^(es|de)/', '', f).replace('/index.html', '')
    t = t.replace('dEUSeXmACHINA', 'dEUS eX mACHINA').replace('About US', 'About')
    # imagen al compartir
    if 'property="og:image"' not in t and clave in IMG:
        w, h = re.findall(r'pixel\w+: (\d+)', subprocess.check_output(['sips', '-g', 'pixelWidth', '-g', 'pixelHeight', str(R / IMG[clave])], text=True))
        tit = html.unescape(re.search(r'<title>(.*?)</title>', t)[1]).replace(' — dEUS eX mACHINA films', '')
        d = re.search(r'<meta name="description" content="([^"]*)"', t)
        url = f"{WEB}/{re.sub('index.html$', '', f)}"
        og = f'<meta property="og:type" content="website">\n<meta property="og:site_name" content="dEUS eX mACHINA films">\n<meta property="og:title" content="{html.escape(tit)}">\n'
        if d: og += f'<meta property="og:description" content="{d[1]}">\n'
        og += f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{WEB}/{IMG[clave]}">\n<meta property="og:image:width" content="{w}">\n<meta property="og:image:height" content="{h}">\n<meta name="twitter:card" content="summary_large_image">\n'
        t = t.replace('</head>', og + '</head>', 1)
    if 'http-equiv="refresh"' not in t:
        if 'comun.css' not in t: t = t.replace('</head>', '<link rel="stylesheet" href="/assets/comun.css?v=1">\n</head>', 1)
        t = t.replace('/assets/menu.js?v=2', '/assets/menu.js?v=3').replace('/assets/laureles-movil.js?v=2', '/assets/laureles-movil.js?v=3')
    # portada
    if clave in ('index.html',):
        t = t.replace('<header class="cab">', '<header class="cab con-velo">', 1)
        t = re.sub(r'\n  <span>EN · ES · DE</span>', '', t)
        if 'class="presenta"' not in t:
            lead = re.search(r'<p class="lead">(.*?)</p>', t)[1]
            t = re.sub(r'(<!-- REEL -->\s*<section class="panel">\s*<video.*?</video>\n)', lambda m: m[1] + f'  <div class="velo"></div>\n  <h1 class="presenta">{lead}</h1>\n', t, count=1, flags=re.S)
        t = t.replace('H=movil?34:84', 'H=movil?Math.min(84,Math.round(34*Math.max(1,innerWidth/400))):84')
        if 'play-portada' not in t:
            t = t.replace('<script src="/assets/qr.js', '<script src="/assets/toque.js?v=2"></script>\n<script src="/assets/play-portada.js?v=1"></script>\n<script src="/assets/qr.js', 1)
    if t != o: p.write_text(t, encoding='utf-8'); print(f)
m = R / 'site.webmanifest'; m.write_text(m.read_text().replace('dEUSeXmACHINA', 'dEUS eX mACHINA'))
