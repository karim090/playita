"""Paso 3, OPCIONAL y PAGO. Claude mira las fotos de candidatos.json y propone playitas. Usa tu propia credencial de la API de Anthropic.
Sin --tope sólo muestra cuánto costaría. Con --tope 2 gasta hasta unos 2 dólares y para; se puede seguir después desde ahí.
Escribe propuestas.json. Lo que te convenza se copia a mano a lugares.json. Necesita Python 3.10 y: pip install anthropic"""
import argparse, base64, os, sys
from comun import *
# dólares por millón de tokens (entrada, salida), diciembre de 2026: https://platform.claude.com/docs/en/about-claude/pricing
PRECIO = {"claude-opus-5-6": (4, 20), "claude-sonnet-5-6": (2, 10), "claude-haiku-5-5": (.1, .5)}
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("zona", nargs="?", default="sierras-chicas"); ap.add_argument("--tope", type=float, default=0, help="máximo a gastar, en dólares")
ap.add_argument("--modelo", default="claude-opus-5-6", choices=PRECIO); a = ap.parse_args()
sys.argv = [sys.argv[0], a.zona]; z = zona()
PEDIDO = """La foto es satelital, mide 300 m de lado (900 x 900 píxeles) y está centrada en un río: {rio}. Buscá lugares donde una familia podría pasar el día junto al agua: playas de arena o grava, pozones, pasto llano pegado a la orilla.
Devolvé sólo los que se ven bien, como mucho dos, con el píxel del lugar (x hacia la derecha, y hacia abajo). Lista vacía si no hay ninguno: es lo más común.
grupo: "a" si parece abierto; "b" si hay casas, alambrados o un predio pegado. nombre: corto, según lo que se ve. texto: una o dos frases en español con lo que muestra la foto. No afirmes nada que la foto no muestre, como la profundidad, la calidad del agua o si se puede entrar."""
CAMPOS = {"x": {"type": "integer"}, "y": {"type": "integer"}, "grupo": {"type": "string", "enum": ["a", "b"]}, "nombre": {"type": "string"}, "texto": {"type": "string"}}
ESQUEMA = {"type": "object", "properties": {"lugares": {"type": "array", "items": {"type": "object", "properties": CAMPOS, "required": list(CAMPOS), "additionalProperties": False}}}, "required": ["lugares"], "additionalProperties": False}
if not os.path.exists(z["dir"]+"/candidatos.json"): sys.exit("Falta candidatos.json: corré antes candidatos.py.")
fv, fp = z["dir"]+"/vistos.json", z["dir"]+"/propuestas.json"
vistos, prop = (leer(f) if os.path.exists(f) else [] for f in (fv, fp))
hechos = {(v["lat"], v["lon"]) for v in vistos}
C = [c for c in leer(z["dir"]+"/candidatos.json") if (c["lat"], c["lon"]) not in hechos]
pe, ps = (p/1e6 for p in PRECIO[a.modelo]); cada = 1800*pe + 800*ps  # la foto son 1.089 tokens; el resto es supuesto
print(f"Faltan mirar {len(C)} fotos con {a.modelo}. Costo estimado: USD {len(C)*cada:.2f} (unos {cada*100:.2g} centavos por foto; el real puede variar).")
if not C or a.tope <= 0: sys.exit("No se gastó nada. Para empezar: --tope con el máximo en dólares.")
import anthropic
cli = anthropic.Anthropic(); gasto = 0
for c in C:
    if gasto + cada > a.tope: print("Llegó al tope."); break
    d = bajar_foto(z["fotos"][c["foto"]], c["lat"], c["lon"], 300, 900); nuevos = []
    if d:
        try:
            r = cli.messages.create(model=a.modelo, max_tokens=8000, output_config={"effort": "medium", "format": {"type": "json_schema", "schema": ESQUEMA}},
                messages=[{"role": "user", "content": [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": base64.standard_b64encode(d).decode()}}, {"type": "text", "text": PEDIDO.format(rio=c["rio"])}]}])
        except (anthropic.AnthropicError, TypeError) as e: sys.exit(f"Falló el pedido a la API: {e}\nGastado hasta acá: unos USD {gasto:.2f}. Lo ya visto quedó guardado.")
        gasto += r.usage.input_tokens*pe + r.usage.output_tokens*ps
        if r.stop_reason != "end_turn": print(c["id"], "sin respuesta útil:", r.stop_reason, "(queda pendiente)"); continue
        for l in json.loads(next(b.text for b in reversed(r.content) if b.type == "text"))["lugares"]:
            if not (0 <= l["x"] <= 900 and 0 <= l["y"] <= 900): continue
            nuevos.append(dict(lat=round(c["lat"]+(450-l["y"])/3/KY, 6), lon=round(c["lon"]+(l["x"]-450)/3/z["kx"], 6), grupo=l["grupo"], nombre=l["nombre"], texto=l["texto"], fuentes=[]))
    prop += nuevos; vistos.append(dict(lat=c["lat"], lon=c["lon"])); guardar(fp, prop); guardar(fv, vistos)
    print(c["id"], c["rio"], [n["nombre"] for n in nuevos], f"USD {gasto:.3f}", flush=True)
print(f"Gastado: unos USD {gasto:.2f}. Hay {len(prop)} propuestas en {fp}: miralas antes de copiarlas a lugares.json.")
