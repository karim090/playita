"""Paso 5. Busca las pistas que delatan a cada lugar: qué hay alrededor en OpenStreetMap, quién pasó según iNaturalist y Wikimedia Commons, y qué nombres tiene cerca.
Escribe pistas.json, que sólo guarda cantidades y nombres del mapa. Lo que baja queda en datos/, fuera del repo."""
import datetime, re
from comun import *
RADIO = dict(camping=200, asador=200, estacionamiento=200, proveeduria=200, bar=200, sendero=60, gente=150, commons=150, nombre=250)
# Cada una suma un punto. "gente" suma dos con 3 personas o más. Las que se probaron y no sirvieron están en prueba.py.
PISTAS = tuple(RADIO)
AGUA = re.compile(r"\b(balneario|balenario|playas?|playita|ollas?|hoya|remanso|vado|poz[oó]n?|baños?|bañadero|cascadas?|salto|chorr\w*|recodo)\b", re.I)
NO_AGUA = re.compile(r"de agua|playa de est|parking|haciendas", re.I)
PIE_O_HUELLA = ("path", "footway", "steps", "track", "bridleway")

class Grilla:
    """Puntos en metros, para buscar rápido los que están cerca."""
    def __init__(self, puntos):
        self.g = collections.defaultdict(list)
        for p in puntos: self.g[int(p[0]//400), int(p[1]//400)].append(p)
    def cerca(self, p, r):
        c = int(p[0]//400), int(p[1]//400); k = int(r//400)+1
        return [q for i in range(-k, k+1) for j in range(-k, k+1) for q in self.g.get((c[0]+i, c[1]+j), ()) if math.hypot(q[0]-p[0], q[1]-p[1]) <= r]

def bajar(z):
    """OSM, iNaturalist y Commons de la caja de la zona. Se baja una sola vez."""
    s, w, n, e = z["caja"]; m = .004; s, w, n, e = s-m, w-m, n+m, e+m; c = f"({s},{w},{n},{e})"
    d = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos"); os.makedirs(d, exist_ok=True)
    def una_vez(nombre, f):
        a = f"{d}/{z['id']}_{nombre}.json"
        if not os.path.exists(a):
            r = f()
            with open(a, "w", encoding="utf-8") as g: json.dump(r, g, ensure_ascii=False)
        return leer(a)
    def overpass(q):
        r = json.loads(pedir("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": f"[out:json][timeout:170];{q}"}).encode()))
        if "remark" in r: sys.exit("Overpass no terminó la consulta: "+r["remark"])
        return r["elements"]
    def ina():
        # sólo fotos con licencia CC que permite obras derivadas y ubicación con 100 m de error o menos
        o, ult = [], 0
        while True:
            r = json.loads(pedir("https://api.inaturalist.org/v2/observations?"+urllib.parse.urlencode(dict(swlat=s, swlng=w, nelat=n, nelng=e, geoprivacy="open", taxon_geoprivacy="open", acc_below=101,
                license="cc0,cc-by,cc-by-nc,cc-by-sa,cc-by-nc-sa", per_page=200, order_by="id", order="asc", id_above=ult, fields="(id:!t,observed_on:!t,location:!t,user:(id:!t))"))))["results"]
            if not r: return o
            o += [[x.get("observed_on"), *map(float, x["location"].split(",")), x["user"]["id"]] for x in r if x.get("location")]; ult = r[-1]["id"]
    def commons():
        o, falta = {}, [(s+.09*i, w+.09*j) for i in range(math.ceil((n-s)/.09)) for j in range(math.ceil((e-w)/.09))]
        for vuelta in range(12):
            otra = []
            for a, b in falta:
                time.sleep(4)
                r = json.loads(pedir("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query", list="geosearch", gsbbox=f"{min(a+.09, n):.4f}|{b:.4f}|{a:.4f}|{min(b+.09, e):.4f}", gsnamespace=6, gslimit=500, format="json"))))
                if "error" in r: otra.append((a, b)); continue
                for x in r["query"]["geosearch"]: o[x["pageid"]] = [x["lat"], x["lon"]]
            falta = otra
            if not falta: return list(o.values())
            time.sleep(60)
        sys.exit("Wikimedia Commons está ocupado. Probá más tarde.")
    def lagos():
        # bordes de los espejos de agua de más de 500 m: en la prueba, los tramos de río que quedaron bajo un dique no cuentan
        o = []
        for x in overpass(f'(way["natural"="water"]["water"!~"^(river|stream|pool|canal|pond)$"]{c};relation["natural"="water"]["water"!~"^(river|stream|pool|canal|pond)$"]{c};);out geom;'):
            b = [[[p["lat"], p["lon"]] for p in g["geometry"]] for g in x.get("members", [x]) if g.get("geometry")]; la, lo = ([p[i] for g in b for p in g] for i in (0, 1))
            if b and max((max(la)-min(la))*KY, (max(lo)-min(lo))*z["kx"]) >= 500 and not re.search("San Antonio|Diquecito", x["tags"].get("name", "")): o += [dict(borde=g) for g in b]
        return o
    return dict(
        rastros=una_vez("rastros", lambda: overpass(f'(nwr["shop"~"^(kiosk|convenience|general|supermarket)$"]{c};nwr["amenity"~"^(bbq|parking|restaurant|cafe|bar|pub|fast_food|ice_cream|toilets)$"]{c};nwr["tourism"~"^(camp_site|caravan_site|picnic_site)$"]{c};nwr["leisure"~"^(picnic_table|firepit)$"]{c};);out tags center;')),
        nombres=una_vez("nombres", lambda: overpass(f'nwr["name"~"olla|hoya|remanso|vado|bañ|balneario|balenario|playa|playita|poz|cascada|salto|chorr|recodo",i]{c};out tags geom;')),
        ina=una_vez("ina", ina), commons=una_vez("commons", commons), lagos=una_vez("lagos", lagos))

def marca(t):
    """Lo que en OSM ya dice «esto es una playa, una cascada o un atractivo». Usarlo como pista sería hacer trampa."""
    return t.get("natural") in ("beach", "water") or t.get("leisure") in ("beach_resort", "swimming_area", "bathing_place", "swimming_pool") or "waterway" in t or t.get("tourism") == "attraction"
def simple(s): return re.sub(r"\W+", " ", s.lower()).strip()

class Detective:
    """Las capas de pistas de una o más zonas, listas para preguntar por un punto."""
    def __init__(self, zonas, kx):
        capas = collections.defaultdict(dict); nombres, gente, fotos, vias, rio = {}, {}, set(), {}, {}
        for z in zonas:
            D = bajar(z)
            for w in leer(z["dir"]+"/caminos.json")["elements"]: vias[w["id"]] = w
            for w in leer(z["dir"]+"/rios.json")["elements"]: rio[w["id"]] = w
            for e in D["rastros"]:
                t, p = e["tags"], e.get("center", e); q = (p["lon"]*kx, p["lat"]*KY, (e["type"], e["id"]))
                if marca(t) or AGUA.search(t.get("name", "")) or t.get("access") in ("private", "no"): continue
                for k, si in dict(camping=t.get("tourism") in ("camp_site", "caravan_site"), asador=t.get("amenity") == "bbq" or t.get("leisure") in ("picnic_table", "firepit") or t.get("tourism") == "picnic_site",
                                  estacionamiento=t.get("amenity") == "parking", proveeduria=t.get("shop") in ("kiosk", "convenience", "general", "supermarket"),
                                  bar=t.get("amenity") in ("restaurant", "cafe", "bar", "pub", "fast_food", "ice_cream"), baños=t.get("amenity") == "toilets").items():
                    if si: capas[k][q[2]] = q
            for e in D["nombres"]:
                t = e["tags"]; n = t["name"]
                if marca(t) or not AGUA.search(n) or NO_AGUA.search(n) or t.get("amenity") == "toilets" or "toilets" in t or (re.search(r"baños?\b", n, re.I) and t.get("building")) or any(k in t for k in ("boundary", "man_made", "route")): continue
                g = e.get("geometry") or [e.get("center", e)]
                for p in g:
                    if p and "lat" in p: nombres[e["type"], e["id"], p["lat"], p["lon"]] = (p["lon"]*kx, p["lat"]*KY, n, (e["type"], e["id"]))
            for dia, la, lo, u in D["ina"]:
                if dia: gente[u, dia, round(la, 3), round(lo, 3)] = (lo*kx, la*KY, u, datetime.date.fromisoformat(dia))
            fotos |= {(lo*kx, la*KY) for la, lo in D["commons"]}
        # senderos y huellas que terminan a 40 m o menos del agua, sin seguir en otro camino
        self.vias, self.rios = vias, rio; puntas = collections.Counter(); self.agua = Segmentos((a, b, w["tags"].get("name", "")) for w in rio.values() for a, b in tramos(w, kx))
        for w in vias.values():
            if w["tags"]["highway"] not in ("proposed", "construction"): puntas.update({(round(p["lon"]*kx), round(p["lat"]*KY)) for p in w["geometry"]})
        for w in vias.values():
            h = w["tags"]["highway"]; g = w["geometry"]
            if w["tags"].get("access") in ("private", "no") or h not in PIE_O_HUELLA+("service",) or g[0] == g[-1]: continue
            for p in (g[0], g[-1]):
                q = p["lon"]*kx, p["lat"]*KY
                if puntas[round(q[0]), round(q[1])] == 1 and self.agua.cerca(q)[0] <= 40: capas["sendero" if h in PIE_O_HUELLA else "entrada"][w["id"], q] = q
        self.capas = {k: Grilla(v.values()) for k, v in capas.items()}
        self.nombres, self.gente, self.fotos, self.visitas = Grilla(nombres.values()), Grilla(gente.values()), Grilla(fotos), gente
    def pistas(self, p, nombre="", propios=()):
        """Pistas de un punto en metros. No cuenta como pista el objeto que ubica al propio punto ni los que repiten su nombre."""
        x = {k: len([q for q in self.capas[k].cerca(p, RADIO.get(k, 200 if k == "baños" else 60)) if q[-1] not in propios]) if k in self.capas else 0 for k in ("camping", "asador", "estacionamiento", "proveeduria", "bar", "sendero", "baños", "entrada")}
        x["gente"] = len({q[2] for q in self.gente.cerca(p, RADIO["gente"])}); x["commons"] = len(self.fotos.cerca(p, RADIO["commons"])); y = simple(nombre)
        x["nombres"] = sorted({q[2] for q in self.nombres.cerca(p, RADIO["nombre"]) if q[3] not in propios and not (y and (y in simple(q[2]) or simple(q[2]) in y))}); x["nombre"] = len(x["nombres"])
        return x
def tramos(w, kx):
    g = [(p["lon"]*kx, p["lat"]*KY) for p in w["geometry"]]; return zip(g, g[1:])
class Segmentos:
    def __init__(self, segs):
        self.g = collections.defaultdict(set)
        for a, b, n in segs:
            k = int(math.dist(a, b)//200)+1
            for i in range(k+1): self.g[int((a[0]+(b[0]-a[0])*i/k)//400), int((a[1]+(b[1]-a[1])*i/k)//400)].add((a, b, n))
    def cerca(self, p):
        """(metros, segmento) del más cercano; sólo es exacto hasta 400 m."""
        c = int(p[0]//400), int(p[1]//400)
        return min(((dist(p, s[0], s[1]), s) for i in (-1, 0, 1) for j in (-1, 0, 1) for s in self.g.get((c[0]+i, c[1]+j), ())), default=(9999, None))
def puntaje(x, usar=PISTAS): return sum(x[k] > 0 for k in usar) + ("gente" in usar and x["gente"] >= 3)

if __name__ == "__main__":
    z = zona(); D = Detective([z], z["kx"]); L = leer(z["dir"]+"/lugares.json"); S = []
    for p in L:
        propios = {(m[1], int(m[2])) for _, u in p["fuentes"] for m in [re.search(r"openstreetmap\.org/(node|way|relation)/(\d+)", u)] if m}
        x = D.pistas((p["lon"]*z["kx"], p["lat"]*KY), p["nombre"], propios)
        for k, propia in (("camping", "camping"), ("asador", "picnic")):  # un camping no es pista de sí mismo
            if propia in p["nombre"].lower(): x[k] = 0
        S.append(dict(lat=p["lat"], lon=p["lon"], puntaje=puntaje(x), **{k: x["nombres"] if k == "nombre" else x[k] for k in PISTAS if x[k]}))
    guardar(z["dir"]+"/pistas.json", S); print(z["id"], len(S), "lugares; por cantidad de pistas:", dict(sorted(collections.Counter(x["puntaje"] for x in S).items())))
