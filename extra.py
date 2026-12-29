"""Paso 4. Suma a cada lugar la gente que pasó (iNaturalist y recorridos GPS de OpenStreetMap), si hay foto, si cae en una reserva y, en Córdoba, la parcela.
Escribe extra.json. Sólo consulta los lugares nuevos o movidos; con --todo vuelve a consultar todos."""
import json, math, os, re, sys, urllib.parse
from comun import *
z = zona(); archivo = z["dir"]+"/extra.json"
viejo = {(x["lat"], x["lon"]): x for x in leer(archivo)} if os.path.exists(archivo) and "--todo" not in sys.argv else {}
def dentro(la, lo, geo):
    def anillo(r):
        c = False
        for (x1, y1, *_), (x2, y2, *_) in zip(r, r[1:]):
            if (y1 > la) != (y2 > la) and lo < (x2-x1)*(la-y1)/(y2-y1)+x1: c = not c
        return c
    ps = geo["coordinates"] if geo["type"] == "MultiPolygon" else [geo["coordinates"]]
    return any(anillo(p[0]) and not any(map(anillo, p[1:])) for p in ps)
def wfs(capa, s, w, n, e, host):
    q = dict(service="WFS", version="2.0.0", request="GetFeature", typeNames="idecor:"+capa, outputFormat="application/json", srsName="EPSG:4326", CQL_FILTER=f"BBOX(geom,{w},{s},{e},{n},'EPSG:4326')")
    return json.loads(pedir(f"https://{host}.mapascordoba.gob.ar/geoserver/ows?"+urllib.parse.urlencode(q)))["features"]
def reservas_osm():
    """Reservas y zonas militares de OpenStreetMap, para donde no llegan las capas de IDECOR."""
    c = "({},{},{},{})".format(*z["caja"])
    r = json.loads(pedir("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": f'[out:json][timeout:100];(wr["boundary"="protected_area"]["name"]{c};wr["leisure"="nature_reserve"]["name"]{c};wr["landuse"="military"]{c};);out geom;'}).encode()))
    if "remark" in r: sys.exit("Overpass no terminó la consulta: "+r["remark"])
    for e in r["elements"]:
        t = e["tags"]; n = "militar" if t.get("landuse") == "military" else "defensa" if "Defensa" in t["name"] else t["name"]
        # los bordes vienen en tramos sueltos: alcanza con contar cuántos cruza una línea que sale del punto
        yield n, [((a["lat"], a["lon"]), (b["lat"], b["lon"])) for g in e.get("members", [e]) if g.get("geometry") for a, b in zip(g["geometry"], g["geometry"][1:])]
def adentro(la, lo, borde): return sum((a[0] > la) != (b[0] > la) and lo < (b[1]-a[1])*(la-a[0])/(b[0]-a[0])+a[1] for a, b in borde) % 2 == 1
def foto(la, lo):
    for k, f in enumerate(z["fotos"]):
        if en_caja(la, lo, f["caja"]) and bajar_foto(f, la, lo, 120, 300): return k
L = leer(z["dir"]+"/lugares.json"); faltan = [p for p in L if (p["lat"], p["lon"]) not in viejo]
res = [(c, f) for c in ("reservas_municipios", "cultura_reservas", "areas_naturales_nacionales_reservasdefensa") for f in wfs(c, *z["caja"], "gn-idecor")] if z.get("idecor") and faltan else []
osm = list(reservas_osm()) if faltan else []
def guarda(): guardar(archivo, [viejo[p["lat"], p["lon"]] for p in L if (p["lat"], p["lon"]) in viejo])
for i, p in enumerate(faltan, 1):
    la, lo = p["lat"], p["lon"]; ry, rx = 80/KY, 80/z["kx"]
    x = dict(lat=la, lon=lo, foto=foto(la, lo))
    x["ina"] = json.loads(pedir(f"https://api.inaturalist.org/v1/observations/observers?lat={la}&lng={lo}&radius=0.1&geoprivacy=open&taxon_geoprivacy=open&per_page=0"))["total_results"]
    g = pedir(f"https://api.openstreetmap.org/api/0.6/trackpoints?bbox={lo-rx},{la-ry},{lo+rx},{la+ry}&page=0").decode()
    x["gps"] = sum(any(math.hypot((float(a)-la)*KY, (float(b)-lo)*z["kx"]) < 60 for a, b in re.findall(r'lat="([-\d.]+)" +lon="([-\d.]+)"', s)) for s in g.split("<trkseg>")[1:])
    if z.get("idecor"):
        x["parcelas"] = [dict(tipo=f["properties"]["Tipo_Parcela"], m2=f["properties"]["Superficie_Tierra_Urbana"] or f["properties"]["Superficie_Tierra_Rural"]) for f in wfs("parcelas", la-ry/2, lo-rx/2, la+ry/2, lo+rx/2, "idecor-ws") if dentro(la, lo, f["geometry"])]
    x["reservas"] = ["defensa" if c.endswith("defensa") else f["properties"]["nombre"] for c, f in res if dentro(la, lo, f["geometry"])]
    if not x["reservas"]: x["reservas"] = sorted({n for n, borde in osm if adentro(la, lo, borde)})
    viejo[la, lo] = x; guarda()  # se guarda en cada paso: si se corta, sigue desde ahí
    print(f"{i}/{len(faltan)}", p["nombre"], {k: v for k, v in x.items() if k not in ("lat", "lon")}, flush=True)
guarda()
