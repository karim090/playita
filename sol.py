"""Paso 6 (opcional, sólo Córdoba). Calcula a qué hora le da el sol a cada lugar el 15 de enero, con el modelo de elevación de 5 m del IGN que publica IDECOR.
Mira el relieve, no los árboles. Repite la cuenta 15 m al norte, sur, este y oeste: si el resultado cambia más de TOPE minutos, el modelo no alcanza y no da la hora.
Escribe sol.json. Sólo consulta los lugares nuevos o movidos; con --todo vuelve a calcular todos."""
import datetime, struct
from comun import *
DIA, HUSO, TOPE, QUEBRADA = datetime.date(2027, 1, 15), -3, 45, 25  # minutos; metros de desnivel en un cuadrado de 80 m
CERCA, LEJOS = ("dem_5m_cba_ext", 600, 5), ("dem_ign_v2_cba_ext", 6000, 50)  # capa, radio y paso en metros

def altura_rumbo(la, lo, h):
    """Altura y rumbo del sol, en grados, a la hora h (decimal, hora argentina). Fórmulas de la NOAA."""
    g = 2*math.pi/365*(DIA.timetuple().tm_yday-1+(h-HUSO-12)/24)
    et = 229.18*(.000075+.001868*math.cos(g)-.032077*math.sin(g)-.014615*math.cos(2*g)-.040849*math.sin(2*g))
    d = .006918-.399912*math.cos(g)+.070257*math.sin(g)-.006758*math.cos(2*g)+.000907*math.sin(2*g)-.002697*math.cos(3*g)+.00148*math.sin(3*g)
    ha, f = math.radians((h*60+et+4*lo-60*HUSO)/4-180), math.radians(la)
    a = math.asin(math.sin(f)*math.sin(d)+math.cos(f)*math.cos(d)*math.cos(ha))
    return math.degrees(a), math.degrees(math.atan2(-math.sin(ha), math.tan(d)*math.cos(f)-math.sin(f)*math.cos(ha))) % 360

def relieve(la, lo, capa, r, paso):
    """Cuadrado de alturas centrado en el punto, por filas de norte a sur. None si el modelo no cubre todo el cuadrado."""
    n = 2*r//paso; y, x = r/KY, r/(111320*math.cos(math.radians(la)))
    d = pedir("https://gn-idecor.mapascordoba.gob.ar/geoserver/ows?"+urllib.parse.urlencode(dict(service="WCS", version="1.0.0", request="GetCoverage", coverage="idecor:"+capa,
        crs="EPSG:4326", bbox=f"{lo-x:.6f},{la-y:.6f},{lo+x:.6f},{la+y:.6f}", width=n, height=n, format="GeoTIFF")))
    if b"outside of the coverage" in d: return None
    if d[:2] not in (b"II", b"MM"): sys.exit("El servicio de alturas respondió: "+d[-300:].decode(errors="replace"))
    # GeoTIFF sin comprimir y en un solo bloque: alcanza con leer seis etiquetas
    e = "<" if d[:2] == b"II" else ">"; i = struct.unpack_from(e+"I", d, 4)[0]; t = {}
    for k in range(struct.unpack_from(e+"H", d, i)[0]):
        c, tipo, cant = struct.unpack_from(e+"HHI", d, i+2+12*k)
        if cant == 1 and tipo in (3, 4): t[c] = struct.unpack_from(e+" HI"[tipo-2], d, i+10+12*k)[0]
    o = t.get(324, t.get(273)); formato = {(16, 1): "H", (16, 2): "h", (32, 3): "f"}.get((t[258], t.get(339, 1)))
    if o is None or formato is None or t.get(259, 1) != 1 or (t[256], t[257]) != (n, n) or t.get(322, n) != n: sys.exit(f"No entiendo el GeoTIFF de {capa}: {t}")
    v = struct.unpack_from(f"{e}{n*n}{formato}", d, o)
    if sum(not 0 < x < 32767 for x in v) > .02*n*n: return None
    return [[x if 0 < x < 32767 else -1e9 for x in v[k*n:k*n+n]] for k in range(n)]

def valor(m, x, y, paso):
    n = len(m); return m[max(0, min(n-1, round(-y/paso+n/2-.5)))][max(0, min(n-1, round(x/paso+n/2-.5)))]
def horas(la, lo, cerca, lejos, dx, dy):
    """Primera y última hora con sol directo, mirando qué tapa el terreno en cada rumbo hasta 6 km."""
    ojo = valor(cerca, dx, dy, 5)+1; con_sol = []
    for k in range(5*12, 21*12+7):
        a, r = altura_rumbo(la, lo, k/12)
        if a <= 0: continue
        s, c, t = math.sin(math.radians(r)), math.cos(math.radians(r)), math.tan(math.radians(a))
        if any(valor(cerca, dx+q*s, dy+q*c, 5)-ojo > q*t for q in range(15, 590, 5)): continue
        if any(valor(lejos, dx+q*s, dy+q*c, 50)-ojo-q*q/1.46e7 > q*t for q in range(600, 5900, 50)): continue
        con_sol.append(k*5)
    return (con_sol[0], con_sol[-1]) if con_sol else None
def sol(la, lo):
    cerca = relieve(la, lo, *CERCA); lejos = cerca and relieve(la, lo, *LEJOS)
    if not lejos: return dict(sin="modelo")
    m = len(cerca)//2; c = [v for f in cerca[m-8:m+8] for v in f[m-8:m+8]]; desnivel = max(c)-min(c)
    v = [horas(la, lo, cerca, lejos, dx, dy) for dx, dy in ((0, 0), (15, 0), (-15, 0), (0, 15), (0, -15))]
    if None in v: return dict(sin="quebrada", desnivel=desnivel)
    x = dict(desnivel=desnivel, desde=sorted(a for a, _ in v)[2], hasta=sorted(b for _, b in v)[2], cambia=[max(k)-min(k) for k in zip(*v)])
    return dict(x, sin="quebrada") if desnivel >= QUEBRADA or max(x["cambia"]) > TOPE else x

if __name__ == "__main__":
    z = zona(); archivo = z["dir"]+"/sol.json"
    if not z.get("idecor"): sys.exit("El modelo de 5 m es sólo de la provincia de Córdoba.")
    L = leer(z["dir"]+"/lugares.json"); hecho = {(x["lat"], x["lon"]): x for x in leer(archivo)} if os.path.exists(archivo) and "--todo" not in sys.argv else {}
    for i, p in enumerate(L, 1):
        k = p["lat"], p["lon"]
        if k in hecho: continue
        hecho[k] = dict(lat=k[0], lon=k[1], **sol(*k)); print(f"{i}/{len(L)}", p["nombre"], hecho[k], flush=True)
        guardar(archivo, [hecho[p["lat"], p["lon"]] for p in L if (p["lat"], p["lon"]) in hecho])
