"""Descarga los envíos de MHGU (juego 17088) de la API pública de GameBanana."""
import json, sys, time, re, html, urllib.request

GAME = 17088
UA = {"User-Agent": "Mozilla/5.0 (personal mod index)"}
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, "mods.json")


def get(url):
    for intento in range(3):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            print("  reintento", url, e)
            time.sleep(2)
    return None


def listar(modelo):
    recs, page = [], 1
    while True:
        d = get(f"https://gamebanana.com/apiv11/{modelo}/Index?_nPage={page}&_nPerpage=50"
                f"&_aFilters%5BGeneric_Game%5D={GAME}")
        if not d:
            break
        recs += d.get("_aRecords", [])
        if d["_aMetadata"].get("_bIsComplete") or not d.get("_aRecords"):
            break
        page += 1
        time.sleep(0.5)
    return recs


def texto(h):
    h = re.sub(r"<br\s*/?>|</p>|</li>|</h\d>", "\n", h or "", flags=re.I)
    h = re.sub(r"<[^>]+>", "", h)
    return re.sub(r"\n{3,}", "\n\n", html.unescape(h)).strip()


def imagenes(prev):
    out = []
    for im in (prev or {}).get("_aImages", []):
        base = im.get("_sBaseUrl")
        if base:
            out.append({"full": f"{base}/{im['_sFile']}",
                        "med": f"{base}/{im.get('_sFile530') or im.get('_sFile220') or im['_sFile']}"})
        elif im.get("_sUrl"):
            out.append({"full": im["_sUrl"], "med": im["_sUrl"]})
    return out


items = []
for modelo in ["Mod", "Tool", "Tutorial", "Wip", "Project", "Script"]:
    lista = listar(modelo)
    print(modelo, len(lista))
    for r in lista:
        rid = r["_idRow"]
        det = get(f"https://gamebanana.com/apiv11/{modelo}/{rid}/ProfilePage") or {}
        time.sleep(0.4)
        cat = det.get("_aCategory") or r.get("_aRootCategory") or {}
        files = [{"nombre": f.get("_sFile"), "tam": f.get("_nFilesize"),
                  "descargas": f.get("_nDownloadCount"), "fecha": f.get("_tsDateAdded"),
                  "desc": f.get("_sDescription"), "version": f.get("_sVersion"),
                  "url": f.get("_sDownloadUrl")} for f in det.get("_aFiles", []) or []]
        items.append({
            "id": rid, "tipo": modelo, "fuente": "GameBanana",
            "nombre": html.unescape(r.get("_sName", "")),
            "url": r.get("_sProfileUrl"),
            "autor": (r.get("_aSubmitter") or {}).get("_sName"),
            "autor_url": (r.get("_aSubmitter") or {}).get("_sProfileUrl"),
            "categoria": html.unescape(cat.get("_sName", "") or ""),
            "creado": r.get("_tsDateAdded"), "modificado": r.get("_tsDateModified"),
            "version": r.get("_sVersion") or det.get("_sVersion"),
            "likes": r.get("_nLikeCount") or det.get("_nLikeCount") or 0,
            "vistas": r.get("_nViewCount") or det.get("_nViewCount") or 0,
            "descargas": det.get("_nDownloadCount") or sum((f["descargas"] or 0) for f in files),
            "obsoleto": r.get("_bIsObsolete", False),
            "destacado": r.get("_bWasFeatured", False),
            "resumen": html.unescape(det.get("_sDescription") or ""),
            "texto": texto(det.get("_sText"))[:4000],
            "tags": [t.get("_sValue") if isinstance(t, dict) else t for t in (det.get("_aTags") or r.get("_aTags") or [])],
            "imagenes": imagenes(det.get("_aPreviewMedia") or r.get("_aPreviewMedia")),
            "archivos": files,
            "requisitos": [{"nombre": html.unescape(q[0]) if isinstance(q, list) else str(q),
                            "url": q[1] if isinstance(q, list) and len(q) > 1 else None}
                           for q in (det.get("_aRequirements") or [])],
        })
        print(" ", modelo, rid, items[-1]["nombre"][:60])



# ---------- Nexus Mods: no tiene sección de MHGU; se recogen los mods que traen MHGU a otros juegos ----------
def nexus(q):
    body = json.dumps({"query": """query($q:String!){ mods(filter:{name:{value:$q,op:WILDCARD}}, count:100){
        nodes{ modId name summary author uploader{ name memberId } createdAt updatedAt endorsements downloads
               version pictureUrl thumbnailUrl category game{ name domainName id } } } }""", "variables": {"q": q}}).encode()
    req = urllib.request.Request("https://api.nexusmods.com/v2/graphql", data=body,
                                 headers={**UA, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["data"]["mods"]["nodes"]
    except Exception as e:
        print("  nexus fallo", q, e)
        return []

def ts(iso):
    import datetime
    try:
        return int(datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp())
    except Exception:
        return None

vistos = set()
for q in ["MHGU", "MHXX", "Generations Ultimate", "Monster Hunter Generations", "MH Generations", "MHGen"]:
    for n in nexus(q):
        dom = n["game"]["domainName"]
        if not dom.startswith("monsterhunter") or (dom, n["modId"]) in vistos:
            continue
        vistos.add((dom, n["modId"]))
        img = n.get("pictureUrl")
        items.append({
            "id": f"nx-{dom}-{n['modId']}", "tipo": "Nexus", "fuente": "Nexus Mods",
            "nombre": html.unescape(n["name"]), "url": f"https://www.nexusmods.com/{dom}/mods/{n['modId']}",
            "autor": n.get("author") or (n.get("uploader") or {}).get("name"),
            "autor_url": f"https://www.nexusmods.com/users/{(n.get('uploader') or {}).get('memberId')}",
            "categoria": n["game"]["name"].replace("Monster Hunter", "MH").strip(),
            "creado": ts(n.get("createdAt")), "modificado": ts(n.get("updatedAt")),
            "version": n.get("version"), "likes": n.get("endorsements") or 0, "vistas": 0,
            "descargas": n.get("downloads") or 0, "obsoleto": False, "destacado": False,
            "resumen": html.unescape(n.get("summary") or ""), "texto": "",
            "tags": [n.get("category")] if n.get("category") else [],
            "imagenes": [{"full": img, "med": n.get("thumbnailUrl") or img}] if img else [],
            "archivos": [], "requisitos": [],
        })
    time.sleep(0.5)
print("Nexus", len(vistos))

# ---------- Fuentes externas recopiladas a mano (externos.json) ----------
ext = os.path.join(AQUI, "externos.json")
if os.path.exists(ext):
    extra = json.load(open(ext, encoding="utf-8"))
    items += extra
    print("Externos", len(extra))

json.dump({"generado": int(time.time()), "items": items},
          open(OUT, "w", encoding="utf-8"), ensure_ascii=False)
datos = json.dumps({"generado": int(time.time()), "items": items}, ensure_ascii=False)
open(os.path.join(os.path.dirname(OUT), "data.js"), "w", encoding="utf-8").write("window.MHGU_DATA = " + datos + ";" + chr(10))
print("total", len(items))
