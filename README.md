# Playita

Mapa de lugares para pasar el día junto al río en las Sierras Chicas de Córdoba, Argentina, desde Río Ceballos hasta Ascochinga. También sirve para armar el mismo mapa en otra zona.

> **Nadie verificó estos lugares en persona.** No está comprobado si se puede entrar, ni la profundidad ni la calidad del agua. Que un punto esté en el mapa no quiere decir que se pueda pasar: si hay alambrado, tranquera o cartel, no entres. Si llovió en la sierra no te metas al río, porque la creciente llega de golpe.

## Ver el mapa

**<https://karim090.github.io/playita/>**

También podés bajar el repo y abrir `index.html` en el navegador. No hay que instalar nada, pero necesita internet para el fondo.

Las fotos satelitales vienen apagadas. Para verlas, marcá «Fotos satelitales» en el panel o tocá el botón que aparece en cada punto. Se apagan solas al recargar la página.

| Color | Qué es | Cantidad |
|---|---|---|
| Azul | Figura con nombre en OpenStreetMap | 18 |
| Naranja | Visto en una foto satelital, para probar | 22 |

El borde negro marca los lugares donde 3 o más personas subieron fotos de naturaleza a iNaturalist. Cada punto muestra la distancia al camino más cercano, si cae en una parcela o una reserva y un enlace a Google Maps. Con las fotos activadas, también la foto del lugar (seis de los 40 no tienen).

Para verlo desde el celular, en la misma red: `python3 -m http.server 8765 --directory publico` y abrí `http://IP-de-tu-compu:8765`.

## Hasta dónde llega

- **Zona:** de Río Ceballos a Ascochinga, unos 32 km de norte a sur y 20 de este a oeste.
- **Qué se miró:** los ríos y arroyos con nombre, y los ríos sin nombre, a menos de 250 m de una calle o sendero.
- **Qué no se miró:** los arroyos chicos sin nombre, los tramos alejados de los caminos y la sierra al oeste de los pueblos, donde no hay foto.
- **Fecha:** las fotos son de 2022 y 2023; el resto de los datos, de diciembre de 2026. El río cambia con cada creciente.
- **Reserva de la Fuerza Aérea:** la Cascada del Perro cae dentro de la Reserva de la Defensa Ascochinga y Las Tres Cascadas está en ese sector. El mapa lo avisa en las dos. Una nota de diciembre de 2025 habla de registro y entrada paga; no hay información confirmada de 2026.
- **Reserva municipal de Salsipuedes:** cinco puntos (dos azules y tres naranjas) caen dentro de la Reserva Hídrica y Natural Municipal. El mapa lo dice en cada uno; no averiguamos sus reglas de acceso.
- **Parcelas:** 9 de los 18 puntos azules caen dentro de una parcela del catastro. Eso no dice si están abiertos o cerrados. Los naranjas que caían en parcelas o en la reserva de la Fuerza Aérea, y los que tenían casas al lado, se sacaron.

## Cómo se eligieron los lugares: uso de IA

Los azules salen de OpenStreetMap. **Los 22 naranjas los eligió Claude, el modelo de Anthropic**, mirando unas 450 fotos satelitales de los ríos en una sesión de Claude Code. También escribió sus nombres y descripciones, y buena parte del código. Esa sesión usó la suscripción del autor: no hubo gasto aparte en la API. Claude puede haber confundido una sombra con un pozón o un campo con una playa.

## Costos

| Paso | ¿Usa IA? | Costo |
|---|---|---|
| Abrir el mapa | No | Gratis, sin cuenta ni key |
| Armar otra zona eligiendo los lugares a mano | No | Gratis, sin cuenta ni key |
| Pedirle a Claude que elija por vos (`elegir_con_claude.py`, opcional) | Sí | Lo pagás vos, con tu propia credencial: alrededor de USD 0,01 a 0,02 por foto |

Una zona como la incluida tiene 384 fotos: entre USD 4 y 9 con el modelo por defecto. En la prueba, 10 fotos costaron USD 0,10; la estimación del script es más alta a propósito.

## Armar tu propia zona

Hace falta Python 3.9 o más nuevo, sin paquetes extra. Se probó en macOS; en Linux y Windows, todavía no. Creá `zonas/mi-zona/zona.json`:

```json
{
 "nombre": "Playitas: Mina Clavero",
 "caja": [-31.735, -65.02, -31.705, -64.985],
 "fotos": [
  {"wms": "https://gn-idecor.mapascordoba.gob.ar/geoserver/wms", "capa": "vuelos_conae_ign_2023",
   "fecha": "2023", "credito": "CONAE / IDECOR", "brillo": 1.4}
 ],
 "idecor": true
}
```

- `caja`: sur, oeste, norte y este, en grados. Hasta 0,5 grados de lado.
- `fotos`: uno o más servicios WMS de imágenes. Si cada uno cubre una parte, agregale su propia `caja`. Se puede dejar vacío (`[]`).
- `idecor`: parcelas y reservas. Sólo dentro de la provincia de Córdoba.
- `fondo`: otro mapa de base, para zonas fuera de la Argentina: `{"url": "https://…/{z}/{x}/{y}.png", "credito": "…"}`.

Después, en orden:

```sh
python3 osm.py mi-zona         # ríos, caminos y lugares con nombre
python3 candidatos.py mi-zona  # página con las fotos del río, para elegir
python3 extra.py mi-zona       # gente, fotos, parcelas y reservas
python3 mapa.py mi-zona        # arma zonas/mi-zona/mapa.html
```

**Para elegir a mano**, abrí `zonas/mi-zona/candidatos.html` y tocá las playitas que veas. La página escribe la línea para pegar en `lugares.json`; completá el nombre y el texto. Hacelo antes de `extra.py`.

**Para que elija Claude**, con Python 3.10 o más nuevo:

```sh
pip install anthropic
ant auth login   # o definí ANTHROPIC_API_KEY; ant: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
python3 elegir_con_claude.py mi-zona           # muestra el costo estimado y no gasta
python3 elegir_con_claude.py mi-zona --tope 2  # gasta hasta unos USD 2 y para
```

Las propuestas quedan en `propuestas.json`. Revisalas y pasá a `lugares.json` las que te convenzan. Con `--modelo` se elige uno más barato. Las que tienen casas o un predio cerca vienen con `"grupo": "b"` y salen en violeta.

Se probó con 10 fotos de la zona incluida: propuso un lugar en las 5 que tenían una playita ya elegida al lado y ninguno en las otras 5. Es una muestra chica y no reemplaza ir a ver.

## De dónde salen las fotos

El repo no trae ninguna foto. Si las activás, tu navegador se las pide a IDECOR, el servicio de mapas de la provincia de Córdoba, cuando abrís un punto; con las fotos apagadas no se pide ninguna. `candidatos.py`, que se corre aparte, arma una página que sí las pide, para elegir lugares. IDECOR no pide registro ni key. Si el servicio no responde, el mapa funciona igual, sin fotos.

Las imágenes son de CONAE y no tienen una licencia abierta clara. Buscamos una fuente que sí la tuviera, y ninguna alcanza para ver playitas de 10 a 30 metros en esta zona:

| Fuente | Licencia | Por qué no sirve acá |
|---|---|---|
| CBERS-4A (INPE, Brasil) | CC BY 4.0 | 2 m por píxel: se ve una playa muy ancha, pero no los pozones ni las playas chicas |
| Sentinel-2 (Copernicus) | Uso libre | 10 m por píxel: una playita entra en uno o dos píxeles |
| IGN, vuelo de Córdoba 2014 | Reutilización libre | Empieza más al sur que todos los puntos del mapa |
| OpenAerialMap | CC BY 4.0 | Sólo cuatro imágenes chicas, en La Granja |

Para usar otras, cambiá `fotos` en `zona.json`. Con `"fotos": []` el mapa sale sin fotos.

## Qué fuentes funcionan en cada lugar

| Fuente | Para qué | Dónde sirve |
|---|---|---|
| OpenStreetMap | Ríos, caminos, lugares con nombre, recorridos GPS | Todo el mundo |
| iNaturalist | Cuánta gente pasó | Todo el mundo |
| IGN (Argenmap) | Mapa de fondo | Argentina |
| CONAE, a través de IDECOR | Fotos satelitales | **Sólo Córdoba**, y no toda |
| IDECOR | Parcelas y reservas | **Sólo Córdoba** |

Si elegís una zona **fuera de Córdoba**, el mapa sale igual, pero sin fotos, parcelas ni reservas, y no afirma nada sobre ellas. Sin fotos no hay candidatos para mirar: quedan los lugares de OpenStreetMap y los que agregues a mano. Para tener fotos hay que configurar otro servicio WMS. Se probó con Mina Clavero (Córdoba) y con el río Tormes (España), usando las fotos y el mapa del IGN español. Fuera de la Argentina hay que configurar también `fondo`.

Los servicios son gratuitos y de otros: los scripts hacen un pedido por segundo. No lo aceleres.

## Licencias

- **OpenStreetMap** (`rios.json`, `caminos.json` y la ubicación de los puntos azules): © colaboradores de OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright).
- **Parcelas y reservas:** IDECOR, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es).
- **Fotos satelitales:** CONAE, a través de IDECOR. El repo no las incluye: el mapa sólo las pide si las activás. No encontramos una licencia que permita redistribuirlas, así que no las copies sin consultar a CONAE.
- **iNaturalist:** sólo se guarda la cantidad de personas, sin fotos ni nombres.
- **Mapa de fondo:** Instituto Geográfico Nacional.
- **Leaflet** (`lib/`): BSD de 2 cláusulas.
- **Código de este repo:** [MIT](LICENSE). No alcanza a los datos ni a las fotos, que siguen con las licencias de arriba.
