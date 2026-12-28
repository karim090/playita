"""Paso 1. Baja de OpenStreetMap los ríos y caminos de la zona. Si la zona no tiene lugares.json, lo arranca con los lugares que ya tienen nombre."""
import json, os, urllib.parse
from comun import *
z = zona(); c = "({},{},{},{})".format(*z["caja"])
def overpass(q):
    r = json.loads(pedir("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": f"[out:json][timeout:100];{q}"}).encode()))
    if "remark" in r: sys.exit("Overpass no terminó la consulta: " + r["remark"])
    return r
for f, q in (("rios", f'way["waterway"~"^(river|stream)$"]{c};out tags geom;'), ("caminos", f'way["highway"]{c};out tags geom;')):
    r = overpass(q); print(f, len(r["elements"]))
    with open(f"{z['dir']}/{f}.json", "w", encoding="utf-8") as a: json.dump(r, a, ensure_ascii=False, separators=(",", ":"))
if os.path.exists(z["dir"]+"/lugares.json"): sys.exit("lugares.json ya existe: no lo toco.")
QUE = {"beach": "una playa", "swimming_area": "un lugar para nadar", "bathing_place": "un balneario", "waterfall": "una cascada", "picnic_site": "una zona de picnic", "camp_site": "un camping"}
r = overpass(f'(nwr["natural"="beach"]{c};nwr["leisure"~"^(swimming_area|bathing_place)$"]{c};nwr["waterway"="waterfall"]{c};nwr["tourism"~"^(picnic_site|camp_site)$"]["name"]{c};);out center tags;')
L = []
for e in r["elements"]:
    t, p = e["tags"], e.get("center", e)
    k = next(t[x] for x in ("natural", "leisure", "waterway", "tourism") if t.get(x) in QUE)
    n = QUE[k]
    L.append(dict(lat=round(p["lat"], 6), lon=round(p["lon"], 6), grupo="c", nombre=t.get("name") or n[n.index(" ")+1:].capitalize()+" sin nombre", texto=f"Figura en OpenStreetMap como {n}.",
        fuentes=[["ubicación: OpenStreetMap", f"https://www.openstreetmap.org/{e['type']}/{e['id']}"]]))
guardar(z["dir"]+"/lugares.json", L); print("lugares con nombre o marcados en OpenStreetMap:", len(L))
