"""Paso 5. Arma el mapa de la zona en un solo archivo HTML: index.html para la zona incluida, zonas/<id>/mapa.html para las demás."""
import os
from comun import *
z = zona(); raiz = os.path.dirname(os.path.abspath(__file__))
seg = caminos(z)
def cerca(la, lo, k): return min((dist((lo*z["kx"], la*KY), a, b) for a, b in seg[k]), default=math.inf)
def largo(x): return f"{round(x, -1) or 10:.0f} m" if x < 950 else f"{x/1000:.1f} km".replace(".", ",")
def sup(m2): return f"{m2/1e4:,.0f} ha".replace(",", ".") if m2 >= 1e4 else f"{m2:,.0f} m²".replace(",", ".")
def plural(n, uno, varios): return f"{n} {uno if n == 1 else varios}"
def notas(x):
    """Lo que juntó extra.py. Lo que no se consultó no se afirma."""
    if not x: return ["Falta buscar gente y fotos de este punto."]
    q = [plural(x["ina"], "persona subió", "personas subieron")+" fotos de naturaleza a menos de 100 m"]*(x["ina"] > 0) + [plural(x["gps"], "recorrido", "recorridos")+" GPS a menos de 60 m"]*(x["gps"] > 0)
    e = ["Gente: " + (" y ".join(q) if q else "sin rastros en internet, lo que no quiere decir que no vaya nadie") + "."]
    if "defensa" in x.get("reservas", []): e.append("OJO: está dentro de la Reserva de la Defensa Ascochinga, de la Fuerza Aérea. "+z.get("reserva_defensa", "Averiguá antes si se puede entrar."))
    e += [f"Está dentro de la {r}." for r in x.get("reservas", []) if r != "defensa"]
    e += [f"Catastro: dentro de una parcela {p['tipo'].lower().replace('urbano', 'urbana')} de {sup(p['m2'])}." for p in x.get("parcelas", [])]
    if x.get("parcelas") == []: e.append("Catastro: el punto no cae dentro de ninguna parcela.")
    return e
X = {(x["lat"], x["lon"]): x for x in leer(z["dir"]+"/extra.json")} if os.path.exists(z["dir"]+"/extra.json") else {}
L = []
for p in leer(z["dir"]+"/lugares.json"):
    la, lo = p["lat"], p["lon"]
    if p["grupo"] not in ("c", "a", "b"): sys.exit(f"{p['nombre']}: el grupo tiene que ser c, a o b.")
    if not en_caja(la, lo, z["caja"]): print("OJO, fuera de la caja de la zona:", p["nombre"])
    x = X.get((la, lo)); a, s = cerca(la, lo, "calle"), cerca(la, lo, "sendero")
    if not x: print("sin datos, correr extra.py:", p["nombre"])
    d = "" if a == s == math.inf else (f"A {largo(a)} de una calle o huella"+(f" y a {largo(s)} de un sendero" if s < a else "") if a < math.inf else f"A {largo(s)} de un sendero")+", en línea recta."
    k = x["foto"] if x else None
    L.append(dict(la=la, lo=lo, g=p["grupo"], n=p["nombre"], t=p["texto"], d=d, f=p["fuentes"], x=(["OJO: "+p["aviso"]] if p.get("aviso") else [])+notas(x), v=int(bool(x) and x["ina"] >= 3),
        i=foto_url(z["fotos"][k], la, lo, 120, 300) if k is not None else "", k=k))
s, w, n, e = z["caja"]
rios = [[[round(p["lat"], 5), round(p["lon"], 5)] for p in r["geometry"]] for r in leer(z["dir"]+"/rios.json")["elements"]
        if r["tags"].get("waterway") == "river" or (r["tags"].get("waterway") == "stream" and r["tags"].get("name"))]
rios = [r for r in rios if any(en_caja(a, b, z["caja"]) for a, b in r)]
def texto(f):
    with open(os.path.join(raiz, f), encoding="utf-8") as a: return a.read()
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
Z = {k: z[k] for k in ("nombre", "caja", "fotos", "fondo", "idecor", "antes_de_ir", "gente", "eleccion", "sin_ubicar", "sin_mirar") if k in z}
pag = texto("plantilla.html")
for k, v in {"/*CSS*/": texto("lib/leaflet.css"), "/*LEAFLET*/": texto("lib/leaflet.js"), "/*ZONA*/{}": js(Z), "/*LUGARES*/[]": js(L), "/*RIOS*/[]": js(rios), "{{titulo}}": z["nombre"].replace("&", "&amp;").replace("<", "&lt;")}.items():
    assert pag.count(k) == 1, k
    pag = pag.replace(k, v)
salida = os.path.join(raiz, "index.html") if z["id"] == "sierras-chicas" else z["dir"]+"/mapa.html"
with open(salida, "w", encoding="utf-8") as a: a.write(pag)
print(len(L), "lugares;", len(pag)//1024, "KB;", salida)
