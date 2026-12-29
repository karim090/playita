"""Paso 7. Arma el mapa en un solo archivo HTML: sin argumento, index.html con todas las zonas incluidas; con el id de una zona, zonas/<id>/mapa.html."""
from comun import *
from pistas import Segmentos
INCLUIDAS = (("Sierras Chicas", ("sierras-chicas",)), ("Punilla", ("punilla-norte", "punilla-sur")), ("Paravachasca", ("paravachasca",)))
# lo que dio prueba.py con las zonas incluidas; en el mapa de otra zona no se muestra
PRUEBA = """<p><b>Prueba a ciegas:</b> escondimos 50 playas conocidas entre 1.196 tramos de río al azar. Con dos puntos o más, las pistas encontraron 29 de las 50 (58 %), pero también marcaron 89 tramos al azar (7 %). Se escapan 4 de cada 10 playas.</p><p>Quedaron afuera la época del año de las fotos, los baños públicos y las horas de sol: no distinguían una playa de un tramo cualquiera, o casi no había datos.</p>"""
raiz = os.path.dirname(os.path.abspath(__file__)); una = [a for a in sys.argv[1:] if not a.startswith("-")]
def largo(x): return f"{round(x, -1) or 10:.0f} m" if x < 950 else f"{x/1000:.1f} km".replace(".", ",")
def sup(m2): return f"{m2/1e4:,.0f} ha".replace(",", ".") if m2 >= 1e4 else f"{m2:,.0f} m²".replace(",", ".")
def plural(n, uno, varios): return f"{n} {uno if n == 1 else varios}"
def notas(z, x, contada):
    """Lo que juntó extra.py. Lo que no se consultó no se afirma. contada: la gente de iNaturalist ya figura entre las pistas."""
    if not x: return ["Falta buscar gente y fotos de este punto."]
    q = [plural(x["ina"], "persona subió", "personas subieron")+" fotos de naturaleza a menos de 100 m"]*(x["ina"] > 0 and not contada) + [plural(x["gps"], "recorrido", "recorridos")+" GPS a menos de 60 m"]*(x["gps"] > 0)
    e = ["Gente: " + (" y ".join(q) if q else "sin rastros en internet, lo que no quiere decir que no vaya nadie") + "."] if q or not contada else []
    if "defensa" in x.get("reservas", []): e.append("OJO: está dentro de la Reserva de la Defensa Ascochinga, de la Fuerza Aérea. "+z["reserva_defensa"] if "reserva_defensa" in z else "OJO: está dentro de una Reserva de la Defensa. Averiguá antes si se puede entrar.")
    if "militar" in x.get("reservas", []): e.append("OJO: en OpenStreetMap figura como zona militar.")
    e += [f"Está dentro de la {r}." for r in x.get("reservas", []) if r not in ("defensa", "militar")]
    e += [f"Catastro: dentro de una parcela {(p['tipo'] or '').lower().replace('urbano', 'urbana')}{' de '+sup(p['m2']) if p['m2'] else ''}." for p in x.get("parcelas", [])]
    if x.get("parcelas") == []: e.append("Catastro: el punto no cae dentro de ninguna parcela.")
    return e
def pistas(x, extra):
    """Las pistas de pistas.py, en palabras."""
    q = []
    if x.get("gente"): n = max(x["gente"], extra["ina"] if extra else 0); q.append(plural(n, "persona subió", "personas subieron")+" fotos de naturaleza a menos de 150 m")
    if x.get("sendero"): q.append("Un sendero o huella termina en el río" if x["sendero"] == 1 else f"{x['sendero']} senderos o huellas terminan en el río")
    for k, uno, varios in (("camping", "camping", "campings"), ("asador", "asador o mesa de picnic", "asadores o mesas de picnic"), ("estacionamiento", "estacionamiento", "estacionamientos"),
                           ("proveeduria", "proveeduría o kiosco", "proveedurías o kioscos"), ("bar", "bar o restaurante", "bares o restaurantes")):
        if x.get(k): q.append(plural(x[k], uno, varios)+" a menos de 200 m")
    if x.get("commons"): q.append(plural(x["commons"], "foto", "fotos")+" en Wikimedia Commons a menos de 150 m")
    if x.get("nombre"): q.append("Nombres cercanos que hablan de agua: "+", ".join(f"«{n}»" for n in x["nombre"][:3]))
    return q
def reloj(m): return f"{m//60}:{m%60:02d}"
def luz(x):
    if x.get("sin") == "modelo": return "Sol: acá no hay modelo de alturas detallado, así que no damos una hora."
    if x.get("sin"): return "Sol: el modelo de alturas no alcanza para este lugar, así que no damos una hora."
    return f"Sol a mediados de enero: de {reloj(x['desde'])} a {reloj(x['hasta'])}, más o menos. Cuenta los cerros, no la sombra de los árboles."
def simplifica(q, tope):
    """Saca los puntos del río que mueven la línea menos de tope metros."""
    deja, pila = {0, len(q)-1}, [(0, len(q)-1)]
    while pila:
        i, j = pila.pop(); d, k = max(((dist(q[k], q[i], q[j]), k) for k in range(i+1, j)), default=(0, 0))
        if d > tope: deja.add(k); pila += [(i, k), (k, j)]
    return sorted(deja)

L, rios, fotos, partes = [], [], [], []
def suma(z, zona_n):
    todos = caminos(z); seg = {k: Segmentos((a, b, "") for a, b in v) for k, v in todos.items()}
    def cerca(la, lo, k):
        p = lo*z["kx"], la*KY; d = seg[k].cerca(p)[0]
        return d if d <= 400 else min((dist(p, a, b) for a, b in todos[k]), default=math.inf)
    def datos(f): return {(x["lat"], x["lon"]): x for x in leer(f"{z['dir']}/{f}.json")} if os.path.exists(f"{z['dir']}/{f}.json") else {}
    X, P, S = datos("extra"), datos("pistas"), datos("sol"); base = len(fotos); fotos.extend(z["fotos"])
    for p in leer(z["dir"]+"/lugares.json"):
        la, lo = c = p["lat"], p["lon"]
        if p["grupo"] not in ("c", "a", "b"): sys.exit(f"{p['nombre']}: el grupo tiene que ser c, a o b.")
        if not en_caja(la, lo, z["caja"]): print("OJO, fuera de la caja de la zona:", p["nombre"])
        x, a, s = X.get(c), cerca(la, lo, "calle"), cerca(la, lo, "sendero")
        for f, D in (("extra", X), ("pistas", P), ("sol", S)):
            if c not in D and (D or f == "extra"): print(f"sin datos, correr {f}.py:", p["nombre"])
        d = "" if a == s == math.inf else (f"A {largo(a)} de una calle o huella"+(f" y a {largo(s)} de un sendero" if s < a else "") if a < math.inf else f"A {largo(s)} de un sendero")+", en línea recta."
        k = x["foto"] if x else None
        o = dict(la=la, lo=lo, g=p["grupo"], z=zona_n, n=p["nombre"], t=p["texto"], d=d, f=p["fuentes"], x=(["OJO: "+p["aviso"]] if p.get("aviso") else [])+notas(z, x, bool(P.get(c, {}).get("gente"))), v=int(bool(x) and x["ina"] >= 3),
            i=foto_url(z["fotos"][k], la, lo, 120, 300) if k is not None else "", k=k if k is None else k+base)
        if c in P: o.update(p=pistas(P[c], x), q=P[c]["puntaje"])
        if c in S: o["s"] = luz(S[c])
        L.append(o)
    for r in leer(z["dir"]+"/rios.json")["elements"]:
        if not (r["tags"].get("waterway") == "river" or (r["tags"].get("waterway") == "stream" and r["tags"].get("name"))) or not any(en_caja(p["lat"], p["lon"], z["caja"]) for p in r["geometry"]): continue
        g = r["geometry"]; g = [(round(g[i]["lat"]*1e5), round(g[i]["lon"]*1e5)) for i in simplifica([(p["lon"]*z["kx"], p["lat"]*KY) for p in g], 10)]
        rios.append([v for a, b in zip([(0, 0)]+g, g) for v in (b[0]-a[0], b[1]-a[1])])  # el primero entero y después la diferencia con el anterior: pesa la mitad
for i, (nombre, ids) in enumerate([("", una)] if una else INCLUIDAS):
    zs = []
    for k in ids: sys.argv[1:] = [k]; zs.append(zona()); suma(zs[-1], i)
    c = [z["caja"] for z in zs]
    t = {k: "".join(dict.fromkeys(z[k]+" " for z in zs if k in z)).strip() for k in ("gente", "eleccion", "sin_mirar") if any(k in z for z in zs)}
    partes.append(dict(t, nombre=nombre or zs[0]["nombre"], caja=[min(x[0] for x in c), min(x[1] for x in c), max(x[2] for x in c), max(x[3] for x in c)], sin_ubicar=[x for z in zs for x in z.get("sin_ubicar", [])], fondo=zs[0].get("fondo"), idecor=any(z.get("idecor") for z in zs)))
Z = dict(nombre=partes[0]["nombre"] if una else "Playitas de las sierras de Córdoba", fotos=fotos, zonas=partes, fondo=partes[0].get("fondo"), idecor=any(z["idecor"] for z in partes), prueba="" if una else PRUEBA)
def texto(f):
    with open(os.path.join(raiz, f), encoding="utf-8") as a: return a.read()
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
pag = texto("plantilla.html")
for k, v in {"/*CSS*/": texto("lib/leaflet.css"), "/*LEAFLET*/": texto("lib/leaflet.js"), "/*ZONA*/{}": js(Z), "/*LUGARES*/[]": js(L), "/*RIOS*/[]": js(rios), "{{titulo}}": Z["nombre"].replace("&", "&amp;").replace("<", "&lt;")}.items():
    assert pag.count(k) == 1, k
    pag = pag.replace(k, v)
salida = os.path.join(raiz, "zonas", una[0], "mapa.html") if una else os.path.join(raiz, "index.html")
with open(salida, "w", encoding="utf-8") as a: a.write(pag)
print(len(L), "lugares;", len(pag.encode())//1024, "KB;", salida)
