"""Prueba a ciegas: ¿las pistas distinguen una playa conocida de un tramo de río al azar?
Esconde las playas que figuran en OpenStreetMap (el objeto que las marca nunca cuenta como pista) y las compara con tramos cada 240 m de los mismos ríos.
El mapa se parte en cuadros de 4 km. Con la mitad de los cuadros se eligieron las pistas; con la otra (--prueba) se mide una sola vez el resultado."""
import hashlib, random
from pistas import *
ZONAS = ("punilla-norte", "punilla-sur", "paravachasca", "sierras-chicas"); KX = 111320*math.cos(math.radians(-31.3))
NO_PLAYA = re.compile("cascada|salto|camping|picnic|azud|segundo pared|baños del c[eé]sar|huertas malas|las tazanas", re.I)  # figuran con nombre, pero no son para bañarse o no se sabe
def cuadro(p): return int(p[0]//4000), int(p[1]//4000)
def mitad(p): return int(hashlib.md5("{},{}".format(*cuadro(p)).encode()).hexdigest(), 16) % 2
def universo():
    global VERANO
    zs = []
    for i in ZONAS: sys.argv[1:] = [i]; zs.append(zona())
    D = Detective(zs, KX)
    t = collections.Counter(epoca(f) for _, f in {(g[2], g[3]) for g in D.visitas.values()}); VERANO = t["verano"]/(t["verano"]+t["invierno"]); print("en toda la zona:", dict(t))
    def ver(p, n=""):
        x = D.pistas(p, n); t = collections.Counter(epoca(f) for _, f in {(g[2], g[3]) for g in D.gente.cerca(p, RADIO["gente"])}); return dict(x, verano=t["verano"], invierno=t["invierno"])
    lagos = Segmentos((*s, "") for z in zs for w in bajar(z)["lagos"] for g in [[(lo*KX, la*KY) for la, lo in w["borde"]]] for s in zip(g, g[1:]))
    calles = Segmentos((a, b, "") for w in D.vias.values() if w["tags"]["highway"] not in ("proposed", "construction") and w["tags"].get("access") not in ("private", "no") for a, b in tramos(w, KX))
    azules = [(p, (p["lon"]*KX, p["lat"]*KY)) for z in zs for p in leer(z["dir"]+"/lugares.json") if p["grupo"] == "c"]; ga = Grilla(q for _, q in azules); C, U = [], []
    for p, q in azules:
        if NO_PLAYA.search(p["nombre"]) and not re.search("balneario|7 cascadas", p["nombre"], re.I): continue
        a, b, _ = D.agua.cerca(q)[1]; x, y = b[0]-a[0], b[1]-a[1]; l = x*x+y*y; t = max(0, min(1, ((q[0]-a[0])*x+(q[1]-a[1])*y)/l)) if l else 0
        q = a[0]+t*x, a[1]+t*y  # se mide desde el río, igual que los tramos al azar
        if calles.cerca(q)[0] <= 250: C.append(dict(p=q, n=p["nombre"], x=ver(q, p["nombre"])))
    vistos = collections.defaultdict(list)
    for w in sorted(D.rios.values(), key=lambda w: w["id"]):
        if not (w["tags"].get("name") or w["tags"].get("waterway") == "river"): continue
        for a, b in tramos(w, KX):
            n = max(1, int(math.dist(a, b)//10))
            for i in range(n):
                p = a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n; c = int(p[0]//400), int(p[1]//400)
                if not any(en_caja(p[1]/KY, p[0]/KX, z["caja"]) for z in zs) or any(math.dist(p, q) < 240 for j in (-1, 0, 1) for k in (-1, 0, 1) for q in vistos[c[0]+j, c[1]+k]) or calles.cerca(p)[0] > 250: continue
                d, s = lagos.cerca(p)
                if d < 150: continue
                vistos[c].append(p)
                if not ga.cerca(p, 300): U.append(dict(p=p, x=ver(p)))
    return C, U
def verano(x):
    """Más visitas en fines de semana de verano que en invierno, y más de lo que da el total de la zona. Con menos de 10 % de chance de que sea casualidad."""
    v, n = x["verano"], x["verano"]+x["invierno"]; return v >= 2 and sum(math.comb(n, i)*VERANO**i*(1-VERANO)**(n-i) for i in range(v, n+1)) < .1
def epoca(f): return "verano" if f.month in (12, 1, 2) and f.weekday() >= 5 else "invierno" if f.month in (6, 7, 8) else None
def intervalo(C, U, si):
    """Rango del 95 % de las tres cuentas (playas, azar, veces), sorteando cuadros enteros: los lugares vecinos se parecen."""
    b = collections.defaultdict(lambda: [0]*4); r = random.Random(1); v = []
    for k, L in ((0, C), (2, U)):
        for o in L: c = b[cuadro(o["p"])]; c[k] += si(o["x"]); c[k+1] += 1
    b = list(b.values())
    for _ in range(1000):
        s = [sum(t) for t in zip(*r.choices(b, k=len(b)))]
        if s[1] and s[3]: v.append((s[0]/s[1], s[2]/s[3], s[0]/s[1]/((s[2]+.5)/s[3])))
    return [(sorted(c)[len(v)//40], sorted(c)[-len(v)//40]) for c in zip(*v)]
def fila(nombre, C, U, si):
    a, b = sum(si(o["x"]) for o in C), sum(si(o["x"]) for o in U); ra, rb = a/len(C), b/len(U); i = intervalo(C, U, si)
    print(f"{nombre:34}{a:4}/{len(C)} {ra:6.1%} ({i[0][0]:.0%}-{i[0][1]:.0%}) {b:5}/{len(U)} {rb:6.1%} ({i[1][0]:.1%}-{i[1][1]:.1%}) {ra/rb if rb else math.inf:6.1f} ({i[2][0]:.1f}-{i[2][1]:.1f})")
def orden(C, U, f):
    """De cada 100 pares playa-tramo, en cuántos la playa tiene más pistas (los empates valen medio)."""
    u = collections.Counter(f(o["x"]) for o in U); return sum(sum(n*(1 if k < v else .5 if k == v else 0) for k, n in u.items())/len(U) for v in (f(o["x"]) for o in C))/len(C)
if __name__ == "__main__":
    m = int("--prueba" in sys.argv); C, U = universo(); C, U = ([o for o in L if mitad(o["p"]) == m] for L in (C, U))
    print(["MITAD PARA ELEGIR LAS PISTAS", "MITAD DE PRUEBA"][m], "\n"+" "*34+"playas conocidas        tramos al azar        cuántas veces más")
    for k in PISTAS+("baños", "entrada"): fila(k, C, U, lambda x: x.get(k, 0) > 0)
    fila("gente: 3 personas o más", C, U, lambda x: x["gente"] >= 3); fila("gente: más en verano", C, U, verano)
    for t, X in (("playas", C), ("azar", U)): v, i = (sum(o["x"][k] for o in X) for k in ("verano", "invierno")); print(f"   visitas en {t}: {v} de fin de semana de verano, {i} de invierno ({v/max(1, v+i):.0%} de verano; en toda la zona, {VERANO:.0%})")
    print()
    for n in (1, 2, 3): fila(f"{n} puntos o más", C, U, lambda x: puntaje(x) >= n)
    for t, usar in (("sin la pista de nombres", [k for k in PISTAS if k != "nombre"]), ("sólo fotos de gente", ["gente", "commons"])): fila("2 puntos o más, "+t, C, U, lambda x: puntaje(x, usar) >= 2)
    print("orden:", round(orden(C, U, puntaje)*100), "de 100")
