# Playita

Mapa de lugares para pasar el día junto al río en las sierras de Córdoba, Argentina: Sierras Chicas, Punilla y Paravachasca. Cada punto muestra las pistas que lo delatan. También sirve para armar el mismo mapa en otra zona.

> **Nadie verificó estos lugares en persona.** No está comprobado si se puede entrar, ni la profundidad ni la calidad del agua. Que un punto esté en el mapa no quiere decir que se pueda pasar: si hay alambrado, tranquera o cartel, no entres. Si llovió en la sierra no te metas al río, porque la creciente llega de golpe.

## Ver el mapa

**<https://karim090.github.io/playita/>**

También podés bajar el repo y abrir `index.html` en el navegador. No hay que instalar nada, pero necesita internet para el fondo.

Las fotos satelitales vienen apagadas. Para verlas, marcá «Fotos satelitales» en el panel o tocá el botón que aparece en cada punto. Se apagan solas al recargar la página.

| Zona | Azules: figuran en OpenStreetMap | Naranjas: sospechas, vistas en una foto satelital | Total |
|---|---|---|---|
| Sierras Chicas | 18 | 22 | 40 |
| Punilla | 123 | 55 | 178 |
| Paravachasca | 27 | 26 | 53 |
| **Todas** | **168** | **103** | **271** |

El borde negro marca los lugares donde 3 o más personas subieron fotos de naturaleza a iNaturalist. Cada punto muestra sus pistas, la distancia al camino más cercano, si cae en una parcela o una reserva, la hora de sol cuando se puede calcular y un enlace a Google Maps. Con las fotos activadas, también la foto del lugar; 39 de los 271 no tienen.

Para verlo desde el celular, en la misma red: `python3 -m http.server 8765 --directory publico` y abrí `http://IP-de-tu-compu:8765`.

## Hasta dónde llega

- **Sierras Chicas:** de Río Ceballos a Ascochinga, unos 32 km de norte a sur y 20 de este a oeste.
- **Punilla:** de Capilla del Monte a Cuesta Blanca, unos 84 km de norte a sur. Son dos carpetas, `punilla-norte` y `punilla-sur`, que el mapa muestra como una sola zona. No hay foto en Tanti, en el oeste del valle ni en la parte alta de Cuesta Blanca.
- **Paravachasca:** de Falda del Carmen y Alta Gracia a Los Molinos, unos 33 km de norte a sur. No hay foto en San Clemente, Potrero de Garay ni el lago Los Molinos.
- **Qué se miró:** los ríos y arroyos con nombre, y los ríos sin nombre, a menos de 250 m de una calle o sendero.
- **Qué no se miró:** los arroyos chicos sin nombre, los tramos alejados de los caminos y los lugares sin foto. Ahí sólo están los puntos de OpenStreetMap.
- **Qué quedó afuera a propósito:** la orilla de los lagos, los diques, las piletas y las cascadas sin nombre.
- **Fecha:** las fotos son de 2022 y 2023; el resto de los datos, de diciembre de 2026. El río cambia con cada creciente.
- **Reserva de la Fuerza Aérea:** la Cascada del Perro cae dentro de la Reserva de la Defensa Ascochinga y Las Tres Cascadas está en ese sector. El mapa lo avisa en las dos. Una nota de diciembre de 2025 habla de registro y entrada paga; no hay información confirmada de 2026.
- **Otras reservas:** cinco puntos (dos azules y tres naranjas) caen en la Reserva Hídrica y Natural Municipal Salsipuedes, dos azules en la Reserva Natural Vaquerías, un azul y un naranja en la Reserva de Uso Múltiple Paravachasca y un azul en la Reserva Quilpo. El mapa lo dice en cada uno; no averiguamos sus reglas de acceso.
- **Parcelas:** 47 de los 168 puntos azules caen dentro de una parcela del catastro. Eso no dice si están abiertos o cerrados. Los naranjas que caían en parcelas o en zona militar, y los que tenían casas al lado, se sacaron.
- **Balnearios de guías turísticas:** de las guías se tomó sólo el nombre; la ubicación sale de OpenStreetMap. Los que no figuran ahí no están en el mapa: el panel los lista en «Nombrados, pero sin ubicar».

## Las pistas

El mapa busca rastros alrededor de cada lugar y los muestra en palabras. Cada pista suma un punto; tres personas o más en iNaturalist suman dos. En los naranjas, un punto es una sospecha floja, dos una sospecha y tres o más una sospecha fuerte. **Ninguna confirma que haya una playa.** De los 103 naranjas, 48 no tienen ninguna pista: sólo se ven en la foto.

Antes de usarlas se midió si distinguen una playa conocida de un tramo de río al azar. El mapa se partió en cuadros de 4 km: con la mitad se eligieron las pistas y la otra mitad se miró una sola vez, con la regla ya fija. El dato que marca a un lugar como playa nunca cuenta como pista.

| Pista | Playas para elegir (76) | Al azar (1.280) | Playas de prueba (50) | Al azar (1.196) |
|---|---|---|---|---|
| Fotos en iNaturalist a menos de 150 m | 55 % | 16 % | 70 % | 20 % |
| Camping a menos de 200 m | 18 % | 0,7 % | 14 % | 1,8 % |
| Estacionamiento a menos de 200 m | 17 % | 0,8 % | 12 % | 1,4 % |
| Nombre cercano que habla de agua | 17 % | 3,7 % | 22 % | 3,0 % |
| Bar o restaurante a menos de 200 m | 14 % | 1,8 % | 12 % | 3,2 % |
| Sendero que termina en el río | 13 % | 2,7 % | 16 % | 2,7 % |
| Foto en Wikimedia Commons a menos de 150 m | 13 % | 2,4 % | 18 % | 1,8 % |
| Asador o mesa de picnic a menos de 200 m | 8 % | 0,4 % | 10 % | 0,8 % |
| Proveeduría o kiosco a menos de 200 m | 7 % | 1,3 % | 10 % | 3,0 % |

### Prueba a ciegas

Con dos puntos o más, las pistas **encontraron 29 de las 50 playas escondidas (58 %)** y marcaron 89 de los 1.196 tramos al azar (7,4 %). Hay 95 % de confianza en que la primera cifra está entre 36 % y 78 %, y la segunda entre 5 % y 10 %.

- Se escapan 4 de cada 10 playas conocidas.
- De cada 4 lugares marcados, 1 era una playa conocida. De los otros 3 no sabemos: puede haber una playa que nadie cargó, o nada.
- Sin la pista de los nombres encuentra 26 de 50. Sólo con las fotos de gente, 16 de 50.
- Las más flojas son bar y proveeduría: en la mitad de prueba aparecen casi 4 y algo más de 3 veces más junto a las playas, pero con tan pocos casos que podría ser casualidad. Se dejaron porque la regla ya estaba fija.
- Quien cargó un balneario en OpenStreetMap pudo cargar también el camping y el estacionamiento de al lado, así que esas pistas pueden parecer mejores de lo que son. Las fotos de gente no tienen ese problema.

### Lo que no sirvió

- **Más gente en verano que en invierno (iNaturalist):** casi no hay datos por lugar. Ninguna de las 126 playas conocidas pasó el filtro. Sumando todas las playas para elegir, 55 % de las visitas fueron en fines de semana de verano, igual que en toda la zona.
- **Hora de sol:** las playas y los tramos al azar tienen lo mismo, unas 12,4 horas a mediados de enero. Queda como información, no como pista.
- **Baños públicos:** sólo 2 de las 76 playas tenían uno cerca. Es muy poco para saber.
- **Entradas de auto que terminan en el río:** no había ninguna junto a las 76 playas para elegir.
- **Nombres del IGN y de IDECOR:** no hay una capa de nombres de lugares del río. En 196 nombres del IGN y 11 capas de IDECOR (calles, barrios, puentes y arroyos) aparecen unos 20 que hablan de agua, casi todos de arroyos o de calles. Los nombres usados como pista salen de OpenStreetMap.

### Sol y sombra

La hora es la primera y la última con sol directo el 15 de enero, según los cerros de alrededor. Usa el modelo de alturas de 5 m del IGN y no cuenta la sombra de los árboles. La cuenta se repite 15 m al norte, sur, este y oeste: si cambia más de 45 minutos, o si hay 25 m o más de desnivel alrededor, el modelo no alcanza y el mapa lo dice en vez de dar una hora. Pasa en 97 de los 271 puntos. En otros 27, casi todos al norte de La Cumbre, no hay modelo de 5 m. Nadie comparó estas horas con el lugar real.

## Cómo se eligieron los lugares: uso de IA

Los azules salen de OpenStreetMap. **Los 103 naranjas los eligió Claude, el modelo de Anthropic**, mirando unas 1.900 fotos satelitales de los ríos en sesiones de Claude Code. También escribió sus nombres y descripciones, y buena parte del código. Esas sesiones usaron la suscripción del autor: no hubo gasto aparte en la API. Claude puede haber confundido una sombra con un pozón o un campo con una playa.

## Costos

| Paso | ¿Usa IA? | Costo |
|---|---|---|
| Abrir el mapa | No | Gratis, sin cuenta ni key |
| Armar otra zona eligiendo los lugares a mano | No | Gratis, sin cuenta ni key |
| Pedirle a Claude que elija por vos (`elegir_con_claude.py`, opcional) | Sí | Lo pagás vos, con tu propia credencial: alrededor de USD 0,01 a 0,02 por foto |

Una zona como Sierras Chicas tiene 384 fotos: entre USD 4 y 9 con el modelo por defecto. En la prueba, 10 fotos costaron USD 0,10; la estimación del script es más alta a propósito.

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

- `caja`: sur, oeste, norte y este, en grados. Hasta 0,5 grados de lado; si es más grande, partila en dos zonas.
- `fotos`: uno o más servicios WMS de imágenes. Si cada uno cubre una parte, agregale su propia `caja`. Se puede dejar vacío (`[]`).
- `idecor`: parcelas y reservas. Sólo dentro de la provincia de Córdoba.
- `fondo`: otro mapa de base, para zonas fuera de la Argentina: `{"url": "https://…/{z}/{x}/{y}.png", "credito": "…"}`.

Después, en orden:

```sh
python3 osm.py mi-zona         # ríos, caminos y lugares con nombre
python3 candidatos.py mi-zona  # página con las fotos del río, para elegir
python3 extra.py mi-zona       # gente, fotos, parcelas y reservas
python3 pistas.py mi-zona      # opcional: pistas alrededor de cada lugar
python3 sol.py mi-zona         # opcional, sólo Córdoba: hora de sol
python3 mapa.py mi-zona        # arma zonas/mi-zona/mapa.html
```

`python3 mapa.py`, sin zona, rehace `index.html` con las tres zonas incluidas. `python3 prueba.py` repite la medición de las pistas y `python3 prueba.py --prueba`, la prueba a ciegas. `pistas.py` baja sus datos a `datos/`, que no se sube al repo.

**Para elegir a mano**, abrí `zonas/mi-zona/candidatos.html` y tocá las playitas que veas. La página escribe la línea para pegar en `lugares.json`; completá el nombre y el texto. Hacelo antes de `extra.py`.

**Para que elija Claude**, con Python 3.10 o más nuevo:

```sh
pip install anthropic
ant auth login   # o definí ANTHROPIC_API_KEY; ant: https://platform.claude.com/docs/en/cli-sdks-libraries/cli/quickstart
python3 elegir_con_claude.py mi-zona           # muestra el costo estimado y no gasta
python3 elegir_con_claude.py mi-zona --tope 2  # gasta hasta unos USD 2 y para
```

Las propuestas quedan en `propuestas.json`. Revisalas y pasá a `lugares.json` las que te convenzan. Con `--modelo` se elige uno más barato. Las que tienen casas o un predio cerca vienen con `"grupo": "b"` y salen en violeta.

Se probó con 10 fotos de Sierras Chicas: propuso un lugar en las 5 que tenían una playita ya elegida al lado y ninguno en las otras 5. Es una muestra chica y no reemplaza ir a ver.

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
| Wikimedia Commons | Fotos con ubicación, como pista | Todo el mundo |
| IGN (Argenmap) | Mapa de fondo | Argentina |
| CONAE, a través de IDECOR | Fotos satelitales | **Sólo Córdoba**, y no toda |
| IDECOR | Parcelas, reservas y modelo de alturas del IGN | **Sólo Córdoba** |

Si elegís una zona **fuera de Córdoba**, el mapa sale igual, pero sin fotos, parcelas ni hora de sol, y no afirma nada sobre ellas. Sin fotos no hay candidatos para mirar: quedan los lugares de OpenStreetMap y los que agregues a mano. Para tener fotos hay que configurar otro servicio WMS. Se probó con Mina Clavero (Córdoba) y con el río Tormes (España), usando las fotos y el mapa del IGN español. Fuera de la Argentina hay que configurar también `fondo`.

Los servicios son gratuitos y de otros: los scripts hacen un pedido por segundo o menos. No lo aceleres.

## Licencias

- **OpenStreetMap** (`rios.json`, `caminos.json`, la ubicación de los puntos azules y las pistas de `pistas.json`): © colaboradores de OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright).
- **Parcelas y reservas:** IDECOR, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/deed.es).
- **Fotos satelitales:** CONAE, a través de IDECOR. El repo no las incluye: el mapa sólo las pide si las activás. No encontramos una licencia que permita redistribuirlas, así que no las copies sin consultar a CONAE.
- **iNaturalist:** sólo se guarda la cantidad de personas, sin fotos ni nombres. Para las pistas se cuentan sólo fotos con licencia Creative Commons.
- **Wikimedia Commons:** sólo se guarda la cantidad de fotos.
- **Alturas:** modelo de 5 m del Instituto Geográfico Nacional, a través de IDECOR. Sólo se guarda la hora calculada.
- **Mapa de fondo:** Instituto Geográfico Nacional.
- **Leaflet** (`lib/`): BSD de 2 cláusulas.
- **Código de este repo:** [MIT](LICENSE). No alcanza a los datos ni a las fotos, que siguen con las licencias de arriba.
