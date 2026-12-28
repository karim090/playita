"""Lo que comparten los scripts: leer la zona, medir distancias, pedir a los servicios y armar los pedidos de fotos."""
import collections, json, math, os, sys, time, urllib.parse, urllib.request
KY = 110900  # metros por grado de latitud
AGENTE = {"User-Agent": "playita/1.0"}

def zona():
    """Lee zonas/<id>/zona.json. El id es el primer argumento; sin argumento, la zona incluida."""
    ids = [a for a in sys.argv[1:] if not a.startswith("-")]
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "zonas", ids[0] if ids else "sierras-chicas")
    if not os.path.exists(f"{d}/zona.json"): sys.exit(f"No existe {d}/zona.json. En el README está cómo crear una zona.")
    z = leer(f"{d}/zona.json")
    s, w, n, e = z["caja"]
    if not (-85 < s < n < 85 and -180 <= w < e <= 180): sys.exit("caja tiene que ser [sur, oeste, norte, este], en grados.")
    if n-s > .5 or e-w > .5: sys.exit("La caja pasa los 0,5 grados de lado: es mucho pedido para servicios gratuitos. Partila en varias zonas.")
    if z.get("idecor") and not (-35.1 < s and n < -29.4 and -65.9 < w and e < -61.7): sys.exit("idecor sólo sirve dentro de la provincia de Córdoba, Argentina. Sacalo de zona.json.")
    z.setdefault("fotos", [])
    for f in z["fotos"]: f.setdefault("caja", z["caja"])
    return dict(z, id=os.path.basename(d), dir=d, kx=111320*math.cos(math.radians((s+n)/2)))

def leer(f):
    with open(f, encoding="utf-8") as a: return json.load(a)
def guardar(f, filas):
    """Una fila por línea, para que los cambios se lean fácil en git."""
    with open(f, "w", encoding="utf-8") as a: a.write("[\n" + ",\n".join(" "+json.dumps(x, ensure_ascii=False) for x in filas) + "\n]\n")

def pedir(url, datos=None):
    """Un pedido por segundo, con 4 intentos."""
    for i in range(4):
        time.sleep(1 + 5*i)
        try:
            with urllib.request.urlopen(urllib.request.Request(url, datos, AGENTE), timeout=120) as r: return r.read()
        except Exception as e: err = e
    sys.exit(f"No respondió {url.split('?')[0]}: {err}. Probá más tarde.")

def en_caja(la, lo, c): return c[0] <= la <= c[2] and c[1] <= lo <= c[3]
def foto_url(f, la, lo, metros, px):
    """Pedido WMS de una foto cuadrada centrada en el punto."""
    x, y = math.radians(lo)*6378137, math.log(math.tan(math.pi/4+math.radians(la)/2))*6378137
    r = metros/2/math.cos(math.radians(la))
    return f["wms"] + ("&" if "?" in f["wms"] else "?") + urllib.parse.urlencode(dict(service="WMS", version="1.1.1", request="GetMap", layers=f["capa"], styles="",
        srs="EPSG:3857", bbox=f"{x-r:.2f},{y-r:.2f},{x+r:.2f},{y+r:.2f}", width=px, height=px, format="image/jpeg"))
def bajar_foto(f, la, lo, metros, px):
    """La foto, o None si el servicio devolvió un cuadrado de un solo color (fuera de la cobertura). Un error no cuenta como falta de foto: reintenta y, si sigue, corta."""
    for i in range(4):
        d = pedir(foto_url(f, la, lo, metros, px) + f"&intento={i}"*(i > 0))  # con la misma URL, IDECOR repite el mismo error
        if d[:2] == b"\xff\xd8": return d if len(d) > px*px/50 else None
    sys.exit(f"El servicio de fotos da error en la capa {f['capa']}: {d[-300:].decode(errors='replace')}")

def dist(p, a, b):
    """Metros del punto p al segmento a-b."""
    x, y = b[0]-a[0], b[1]-a[1]; l = x*x+y*y
    t = max(0, min(1, ((p[0]-a[0])*x+(p[1]-a[1])*y)/l)) if l else 0
    return math.hypot(p[0]-a[0]-t*x, p[1]-a[1]-t*y)
PIE = ("path", "footway", "steps", "pedestrian", "cycleway", "bridleway")
def caminos(z):
    """Segmentos en metros, separados en calles y senderos. Saltea lo privado y lo que no está hecho."""
    seg = {"calle": [], "sendero": []}
    for w in leer(z["dir"]+"/caminos.json")["elements"]:
        t = w["tags"]
        if t["highway"] in ("proposed", "construction") or t.get("access") in ("private", "no"): continue
        q = [(p["lon"]*z["kx"], p["lat"]*KY) for p in w["geometry"]]
        seg["sendero" if t["highway"] in PIE else "calle"] += zip(q, q[1:])
    return seg
