"""Paso 2. Marca un punto cada 240 m de río, a menos de 250 m de una calle o sendero y donde haya foto.
Escribe candidatos.json y candidatos.html, una página para mirar las fotos y elegir. No gasta nada."""
import collections, html, math
from comun import *
z = zona()
if not z["fotos"]: sys.exit("La zona no tiene fotos en zona.json: no hay nada para mirar. El mapa sale igual, con los lugares de lugares.json.")
seg = caminos(z); grilla = collections.defaultdict(set)
for a, b in seg["calle"]+seg["sendero"]:
    n = int(math.dist(a, b)//200)+1
    for i in range(n+1): grilla[int((a[0]+(b[0]-a[0])*i/n)//400), int((a[1]+(b[1]-a[1])*i/n)//400)].add((a, b))
def cerca(p):
    c = int(p[0]//400), int(p[1]//400)
    return min((dist(p, *s) for i in (-1, 0, 1) for j in (-1, 0, 1) for s in grilla.get((c[0]+i, c[1]+j), ())), default=9999)
def con_nombre(w): return w["tags"].get("name") or w["tags"].get("waterway") == "river"
pts, out = [], []
for w in sorted((w for w in leer(z["dir"]+"/rios.json")["elements"] if "waterway" in w["tags"] and con_nombre(w)), key=lambda w: w["tags"].get("name", "~")):
    g = [(p["lon"]*z["kx"], p["lat"]*KY) for p in w["geometry"]]
    for a, b in zip(g, g[1:]):
        n = max(1, int(math.dist(a, b)//10))
        for i in range(n):
            p = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n; la, lo = p[1]/KY, p[0]/z["kx"]
            k = next((k for k, f in enumerate(z["fotos"]) if en_caja(la, lo, f["caja"])), None)
            if k is None or not en_caja(la, lo, z["caja"]) or any(math.dist(p, q) < 240 for q in pts) or cerca(p) > 250: continue
            pts.append(p); out.append(dict(id=len(out)+1, rio=w["tags"].get("name", "río sin nombre"), lat=round(la, 6), lon=round(lo, 6), foto=k))
guardar(z["dir"]+"/candidatos.json", out)
figs = "".join(f'<figure><img loading="lazy" width="450" height="450" alt="" data-la="{o["lat"]}" data-lo="{o["lon"]}" style="filter:brightness({z["fotos"][o["foto"]].get("brillo", 1)})" src="{html.escape(foto_url(z["fotos"][o["foto"]], o["lat"], o["lon"], 300, 900))}"><figcaption>{o["id"]} · {html.escape(o["rio"])} · <a target="_blank" rel="noopener" href="https://www.openstreetmap.org/?mlat={o["lat"]}&mlon={o["lon"]}#map=17/{o["lat"]}/{o["lon"]}">mapa</a></figcaption></figure>' for o in out)
with open(z["dir"]+"/candidatos.html", "w", encoding="utf-8") as a: a.write(f"""<!DOCTYPE html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Candidatos: {html.escape(z["nombre"])}</title>
<style>body{{font:15px/1.4 system-ui,sans-serif;margin:0 16px 16px}}header{{position:sticky;top:0;background:#fff;padding:10px 0;z-index:1}}textarea{{width:100%;height:90px;box-sizing:border-box}}main{{display:flex;flex-wrap:wrap;gap:12px}}figure{{margin:0}}img{{cursor:crosshair;background:#ddd;max-width:100%}}</style>
<header>Cada foto mide 300 m de lado. Tocá el lugar exacto de una playita: abajo aparece la línea para pegar en <code>lugares.json</code>, con nombre y texto para completar. Grupo «a»: para probar; «b»: con casas o predio cerca.<textarea id="t" readonly></textarea></header><main>{figs}</main>
<script>document.querySelectorAll("img").forEach(i=>i.onclick=e=>{{const r=i.getBoundingClientRect(),x=((e.clientX-r.left)/r.width-.5)*300,y=(.5-(e.clientY-r.top)/r.height)*300;
t.value+=JSON.stringify({{lat:+(+i.dataset.la+y/{KY}).toFixed(6),lon:+(+i.dataset.lo+x/{z["kx"]:.1f}).toFixed(6),grupo:"a",nombre:"",texto:"",fuentes:[]}})+",\\n";t.scrollTop=1e6;i.style.outline="4px solid #f28e00"}})</script></html>""")
print(len(out), "candidatos;", dict(collections.Counter(o["rio"] for o in out).most_common(12))); print("Abrí", z["dir"]+"/candidatos.html")
