"""Convierte las tablas "## Entradas" de las notas de investigación en externos.json para la página."""
import glob, json, os, re, sys, datetime

AQUI = os.path.dirname(os.path.abspath(__file__))
NOTAS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "..", "research_notes", "Fuentes de mods de MHGU")
SUBTIPO = {"mod": "Mod", "plugin": "Plugin", "herramienta": "Herramienta", "coleccion": "Colección",
           "proyecto": "Proyecto", "tutorial": "Tutorial", "parche": "Parche", "comunidad": "Comunidad",
           "creador": "Creador", "traduccion": "Traducción"}


def fecha(s):
    s = (s or "").strip()
    for fmt in ("%Y-%m-%d", "%Y-%m", "%Y"):
        try:
            return int(datetime.datetime.strptime(s, fmt).timestamp())
        except ValueError:
            pass
    return None


def limpiar(c):
    c = c.strip()
    m = re.match(r"\[([^\]]*)\]\(([^)]+)\)", c)  # enlace markdown -> url
    return m.group(2) if m else c.strip("<>` ")


def imagen_github(url):
    m = re.match(r"https?://github\.com/([^/#?]+)/([^/#?]+)/?$", url)
    if not m or m.group(2) in ("wiki",):
        return []
    img = f"https://opengraph.githubassets.com/1/{m.group(1)}/{m.group(2)}"
    return [{"full": img, "med": img}]


salida, vistos = [], set()
for archivo in sorted(glob.glob(os.path.join(NOTAS, "*.md"))):
    texto = open(archivo, encoding="utf-8").read()
    if "## Entradas" not in texto:
        continue
    filas = texto.split("## Entradas", 1)[1].splitlines()
    cab = None
    for linea in filas:
        if not linea.strip().startswith("|"):
            if cab and linea.startswith("#"):
                break
            continue
        celdas = [c.strip() for c in linea.strip().strip("|").split("|")]
        if cab is None:
            cab = [c.lower() for c in celdas]
            continue
        if set("".join(celdas)) <= set("-: "):
            continue
        r = dict(zip(cab, celdas))
        url = limpiar(r.get("url", ""))
        if not url.startswith("http") or re.search(r"gamebanana\.com/(games/17088|games/17117|mods/\d)|nexusmods\.com|vbbbs", url):
            continue
        clave = url.rstrip("/").lower()
        if clave in vistos:
            continue
        vistos.add(clave)
        fuente = r.get("fuente", "") or re.sub(r"^https?://(www\.)?([^/]+).*", r"\2", url)
        tipo = (r.get("tipo", "") or "").lower().strip()
        salida.append({
            "id": f"ext-{len(salida) + 1}", "tipo": "Externo", "fuente": fuente,
            "subtipo": SUBTIPO.get(tipo, tipo.capitalize()), "idioma": r.get("idioma", ""),
            "nombre": r.get("nombre", url), "url": url, "autor": r.get("autor", ""), "autor_url": "",
            "categoria": SUBTIPO.get(tipo, tipo.capitalize()) or "Otros",
            "creado": None, "modificado": fecha(r.get("fecha")), "version": "",
            "likes": 0, "vistas": 0, "descargas": 0, "obsoleto": False, "destacado": False,
            "resumen": r.get("descripcion", ""), "texto": "", "tags": [fuente, r.get("idioma", "")],
            "imagenes": imagen_github(url), "archivos": [], "requisitos": [],
            "nota": os.path.basename(archivo),
        })

json.dump(salida, open(os.path.join(AQUI, "externos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("entradas externas:", len(salida))
