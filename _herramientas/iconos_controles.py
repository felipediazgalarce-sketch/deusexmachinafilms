"""Cambia las palabras play / pause / close por iconos en las páginas publicadas (EN, ES, DE).
Se puede correr varias veces: lo ya cambiado no se toca. Uso: python3 _herramientas/iconos_controles.py"""
import re, subprocess, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
PLAY, PAUSA, X = ('<i class="ico ico-%s" aria-hidden="true"></i>' % n for n in ('play', 'pausa', 'cerrar'))
CERRAR = {'en': 'Close', 'es': 'Cerrar', 'de': 'Schließen'}
VER = {'en': 'Play', 'es': 'Ver', 'de': 'Abspielen'}
fs = subprocess.check_output(['git', 'ls-files', '*.html'], cwd=R, text=True).split()
fs = [f for f in fs if not f.startswith(('_', 'archivo'))]
for f in fs:
    p = R / f; t = o = p.read_text(encoding='utf-8')
    l = f[:2] if f[:3] in ('es/', 'de/') else 'en'
    c, v = CERRAR[l], VER[l]
    # botones y rótulos escritos en la página
    t = t.replace('<button class="cerrar" id="cerrar">close ×</button>', f'<button class="cerrar" id="cerrar" aria-label="{c}">{X}</button>')
    t = t.replace('<button class="cerrar" id="cerrar" aria-label="Close">close ×</button>', f'<button class="cerrar" id="cerrar" aria-label="{c}">{X}</button>')
    t = t.replace('<button id="pp">play</button>', f'<button id="pp" aria-label="{v}">{PLAY}</button>')
    t = re.sub(r'(<span class="(?:play-movil|play)")>play</span>', rf'\1>{PLAY}</span>', t)
    t = t.replace('aria-hidden="true">play</span>', f'aria-hidden="true">{PLAY}</span>')
    t = re.sub(r'(<a class="ver"[^>]*)>play</a>', rf'\1 aria-label="{v}">{PLAY}</a>', t)
    t = t.replace(' title="play"', '')
    # lo que cambia mientras se usa
    t = t.replace("pp.textContent=s?'pause':'play'", f"pp.innerHTML=s?'{PAUSA}':'{PLAY}'")
    t = t.replace("const textoPlay=()=>'play'", f"const textoPlay=()=>'{PLAY}'")
    t = t.replace(".textContent=textoPlay(", ".innerHTML=textoPlay(")
    t = t.replace("cp.textContent='play'", f"cp.innerHTML='{PLAY}'")
    t = re.sub(r"(cp|cm)\.textContent=(centro|t\.classList\.contains\('centro'\))\?'play':", lambda m: f"{m[1]}.innerHTML={m[2]}?'{PLAY}':", t)
    t = t.replace("ab?'close':", "ab?'':")
    if 'class="ico ' in t and 'iconos.css' not in t:
        t = t.replace('</head>', '<link rel="stylesheet" href="/assets/iconos.css?v=1">\n</head>', 1)
    if t != o: p.write_text(t, encoding='utf-8'); print('cambiada', f)
