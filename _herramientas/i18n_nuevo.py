"""Traduccion del diseño nuevo: ademas de los textos del HTML, traduce los textos que
viven dentro del codigo (cadenas de los <script>, short-films.json, coming-soon-datos.js).

Regla: una cadena se traduce solo si su texto exacto es una clave del diccionario.
Las cadenas con HTML adentro se traducen por trozos (el texto entre etiquetas).
FALTAN junta las cadenas en ingles que no encontraron traduccion (para revisarlas).
"""
import re, html, json

FALTAN = {}
CADENA = re.compile(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", re.S)
COMENT = re.compile(r'/\*.*?\*/|(?<![:\'"\\])//[^\n]*', re.S)

LANG = 'es'
PREMIOS = {'es': [('Official Selection', 'Selección Oficial'), ('Best Film', 'Mejor Película'), ('Mention for Choreography', 'Mención por coreografía'),
                  ('Best Sound & Music', 'Mejor Sonido y Música'), ('Honorable Mention', 'Mención Honrosa'), ('Finalist', 'Finalista'),
                  ('Winner', 'Ganador'), ('Premiere', 'Estreno')],
           'de': [('Official Selection', 'Offizielle Auswahl'), ('Best Film', 'Bester Film'), ('Mention for Choreography', 'Erwähnung für Choreografie'),
                  ('Best Sound & Music', 'Bester Ton & Musik'), ('Honorable Mention', 'Lobende Erwähnung'), ('Winner', 'Gewinner')]}
PAISES = {'es': {'United States': 'Estados Unidos', 'USA': 'EE. UU.', 'Mexico': 'México', 'Peru': 'Perú', 'Spain': 'España', 'Romania': 'Rumania',
                 'Ukraine': 'Ucrania', 'Canada': 'Canadá', 'Greece': 'Grecia', 'Brazil': 'Brasil', 'Italy': 'Italia', 'Netherlands': 'Países Bajos',
                 'Sweden': 'Suecia', 'Austria': 'Austria'},
          'de': {'United States': 'USA', 'Mexico': 'Mexiko', 'Spain': 'Spanien', 'Romania': 'Rumänien', 'Canada': 'Kanada', 'Greece': 'Griechenland',
                 'Brazil': 'Brasilien', 'Italy': 'Italien', 'Netherlands': 'Niederlande', 'Sweden': 'Schweden', 'Austria': 'Österreich',
                 'Colombia': 'Kolumbien', 'Bolivia': 'Bolivien', 'Argentina': 'Argentinien', 'Australia': 'Australien', 'Indonesia': 'Indonesien'}}

def reglas(c, DIC):
    """Rotulos armados (premio — festival — pais · año) y 'Status: ...'. None si no aplica."""
    if re.search(r'[(){}=;<>$`]', c): return None
    if c.startswith('Status: ') and c[8:] in DIC: return DIC.get('Status:', 'Status:') + ' ' + DIC[c[8:]]
    if not (' · ' in c or ' — ' in c or any(c.startswith(a) for a, _ in PREMIOS[LANG])): return None
    r = c
    for a, b in PREMIOS[LANG]:
        if r.startswith(a + ' ') or r == a: r = b + r[len(a):]; break
    for a, b in PAISES[LANG].items():
        r = re.sub(r'\b%s(?= · | —|,|$)' % re.escape(a), b, r)
    return r if r != c else None

def _norm(s): return re.sub(r'\s+', ' ', s).strip()

def _anotar(clave, donde):
    if re.search(r'[A-Za-z]{3}', clave) and not re.match(r'^[\w./?=&%-]+$', clave):
        FALTAN.setdefault(clave, donde)

def texto(s, DIC, donde, anotar=True):
    """Una cadena de texto plano (sin HTML)."""
    c = _norm(html.unescape(s))
    if not c: return s
    if c in DIC:
        ini = re.match(r'^\s*', s).group(0); fin = re.search(r'\s*$', s).group(0)
        return ini + DIC[c] + fin
    r = reglas(c, DIC)
    if r: return r
    if anotar: _anotar(c, donde)
    return s

def trozos_html(t, DIC, donde, escapar=True, anotar=True):
    partes = re.split(r'(<[^>]+>|\$\{[^}]*\})', t)
    dentro = None
    for i, s in enumerate(partes):
        if s.startswith('<'):
            m = re.match(r'<\s*(/?)\s*(script|style|title)\b', s, re.I)
            if m: dentro = None if m.group(1) else m.group(2).lower()
            continue
        if s.startswith('${') or dentro or not s.strip(): continue
        c = _norm(html.unescape(s))
        if c in DIC:
            ini = re.match(r'^\s*', s).group(0); fin = re.search(r'\s*$', s).group(0)
            v = DIC[c]
            partes[i] = ini + (html.escape(v, quote=False) if escapar else v) + fin
        elif reglas(c, DIC):
            partes[i] = html.escape(reglas(c, DIC), quote=False) if escapar else reglas(c, DIC)
        elif anotar: _anotar(c, donde)
    return ''.join(partes)

def cadena_js(lit, DIC, donde):
    q, cuerpo = lit[0], lit[1:-1]
    if q != '`' and '\\' in cuerpo:
        try: real = json.loads('"' + cuerpo.replace('\\\'', "'").replace('"', '\\"') + '"')
        except Exception: real = cuerpo
    else: real = cuerpo
    c = _norm(real)
    if c in DIC or reglas(c, DIC):
        v = DIC[c] if c in DIC else reglas(c, DIC)
        if q == '`': v = v.replace('\\', '\\\\').replace('`', '\\`').replace('${', '\\${')
        else: v = v.replace('\\', '\\\\').replace(q, '\\' + q)
        return q + v + q
    if '<' in cuerpo or '${' in cuerpo:
        return q + trozos_html(cuerpo, DIC, donde, escapar=False) + q
    _anotar(c, donde) if re.search(r'[a-z] [a-z]', c) else None
    return lit

def script(js, DIC, donde):
    # se protegen los comentarios para no confundir sus apostrofes con cadenas
    guard = []
    def g(m): guard.append(m.group(0)); return '\x01%d\x01' % (len(guard) - 1)
    js = COMENT.sub(g, js)
    js = CADENA.sub(lambda m: cadena_js(m.group(0), DIC, donde), js)
    return re.sub(r'\x01(\d+)\x01', lambda m: guard[int(m.group(1))], js)

def pagina(t, DIC, donde):
    """HTML completo: textos visibles, atributos de texto y cadenas de los scripts."""
    # parrafos con etiquetas internas que son una clave entera
    guardados = []
    def parrafo(m):
        c = _norm(m.group(2))
        if '<' not in c or c not in DIC: return m.group(0)
        guardados.append(DIC[c]); return m.group(1) + '\x00%d\x00' % (len(guardados) - 1) + m.group(3)
    t = re.sub(r'(<p\b[^>]*>)(.*?)(</p>)', parrafo, t, flags=re.S)
    # scripts aparte
    scripts = []
    def sc(m):
        scripts.append(m.group(1) + script(m.group(2), DIC, donde) + m.group(3))
        return '\x02%d\x02' % (len(scripts) - 1)
    t = re.sub(r'(<script\b[^>]*>)(.*?)(</script>)', sc, t, flags=re.S)
    t = trozos_html(t, DIC, donde)
    # atributos legibles
    t = re.sub(r'\b(alt|title|aria-label|placeholder)="([^"]+)"',
               lambda m: '%s="%s"' % (m.group(1), html.escape(texto(html.unescape(m.group(2)), DIC, donde), quote=True)), t)
    t = re.sub(r'\x02(\d+)\x02', lambda m: scripts[int(m.group(1))], t)
    return re.sub(r'\x00(\d+)\x00', lambda m: guardados[int(m.group(1))], t)

def datos_json(o, DIC, donde, clave=None):
    NO = {'id', 'yt', 'vimeo', 'png', 'img', 'clip', 'src', 'href', 'url', 'verde', 'tipo_id'}
    if isinstance(o, dict): return {k: (v if k in NO else datos_json(v, DIC, donde, k)) for k, v in o.items()}
    if isinstance(o, list): return [datos_json(v, DIC, donde, clave) for v in o]
    if isinstance(o, str):
        if '<' in o: return trozos_html(o, DIC, donde, escapar=False)
        return texto(o, DIC, donde)
    return o
