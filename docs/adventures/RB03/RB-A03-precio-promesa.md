# RB-A03 · El precio de una promesa
**Lugar:** Mercado de la Encrucijada y ruta al Valle de las Mil Linternas. **Tipo:** comercio, confianza y cooperación. **NPC:** Ressa (si ya conocida; si no, presentación), Basto (si fue conocido, reconocerlo; si no, omitir su intervención). **Entrada:** mercado descubierto; el estado del puente se lee, no se cambia arbitrariamente. Si el piloto está pendiente, ofrecer encargo de distribución sin activar ni anticipar el colapso. La ruta al valle debe estar descubierta y ser válida antes de viajar.

### Escena 01 · Tres sacos y una deuda

En el mercado vendían manzanas doradas, lámparas que olían a lavanda y un ungüento que, según su vendedor, curaba cualquier cosa excepto la mala suerte y el matrimonio.

Ressa discutía con un mercader frente a tres sacos de harina.

—Prometí seis.

—Trajo dinero para tres.

—También traje una promesa.

—No puedo molerla, señora.

[R] se acercó cuando Ressa desató uno de los sacos. En el interior, la harina era buena. En el valle preparaban pan para los viajeros del próximo encuentro de linternas. El molino necesitaba una pieza nueva y Ressa había calculado mal el coste.

—Podría llevar tres —dijo—. Pero entonces tendré que decidir qué horno se queda apagado.

**Acciones:** sugerir averiguar quién puede compartir la carga o preguntar al mercader qué necesita a cambio. El mercader necesita que sus sacos lleguen sin romperse; existe un pedido pendiente de transporte. No cobrar monedas inexistentes ni generar recursos infinitos.

### Escena 02 · El camino y el trato

El mercader sacó un cordel y lo tendió sobre un mapa. Ressa miró los caminos. Si el puente estaba abierto, el recorrido era corto; si no, los viajeros debían rodear el río por el bosque, el vado y los senderos conocidos. En cualquier caso, la harina no debía mojarse.

**Variantes obligatorias del puente:**
- `restricted`: Ressa recuerda la ayuda anterior si existe ese recuerdo. Consultar paso permitido; no cruzar con carga si la restricción lo impide.
- `closed`: el puente no existe como paso. Usar únicamente rutas abiertas y conocidas, por ejemplo mercado→cruce→bosque→vado→campamento→linternas si todas están descubiertas y accesibles.
- `provisional`: respetar condiciones de acceso y reparación pendiente. No presentar el arreglo como completado.
- `open` / piloto no resuelto: consultar acceso normal, sin insinuar el futuro.

—Hay una cosa que no me gusta de los caminos —dijo Ressa—. Siempre parecen más cortos cuando los dibuja otra persona.

**Decisión:** A negociar con el mercader un trabajo de escolta y acordar carga extra (requiere ruta válida, acuerdo explícito y capacidad de transporte); B llevar los tres sacos disponibles y acordar con el valle repartirlos (requiere ruta válida); C aplazar y buscar una ruta segura o ayuda (no hay transporte hasta verificarla). La cooperación de otro Raider puede repartir tareas solo con consentimiento; sin conexión, Ressa permite las rutas A/B si son válidas. No simular presencia del segundo jugador.

### Escena 03A · El pan de otros

El último saco llegó con la cuerda deshilachada. Ressa lo recibió en la puerta del horno y dejó escapar una risa que se parecía mucho a un suspiro.

Si Basto fue conocido y está disponible: —He venido a supervisar —dijo Basto—. Es un oficio agotador. Necesitaré dos rebanadas.

Si no: el panadero apartó un cuenco y dejó sitio a [R] junto al fuego.

Cuando salió el primer pan, Ressa lo partió en dos. No ofreció discursos. Entregó una mitad al viajero que esperaba en la puerta.

**Resultado:** `flour_trade_completed`; contrato cumplido y testimonio de colaboración. Recuerdo: pan partido. Eco: mercader reconoce el cumplimiento, Ressa ofrece apoyo cuando esté disponible. No añadir dinero o ítems fuera de las reglas autorizadas.

### Escena 03B · El pan más pequeño

En el valle había seis hornos y harina para menos de la mitad. Ressa habló con los panaderos, uno por uno. Algunos protestaron. Una anciana abrió su despensa y sacó un pequeño saco de centeno.

—Mi madre hacía pan con menos —dijo—. Pero nunca sin invitar a nadie.

Aquella noche los panes fueron pequeños. Nadie fingió que era lo mismo. El último viajero recibió una porción caliente y una silla junto al fuego.

**Resultado:** `flour_shared`; reparto acordado y escasez explícita. Recuerdo: el pan pequeño. Eco: los panaderos recuerdan la transparencia; la necesidad de harina permanece pendiente en una futura escena si se aprueba.

### Escena 03C · La deuda escrita

Ressa anotó los tres sacos en un papel, junto a la fecha y el nombre del mercader. Lo dobló con cuidado.

—No voy a prometer que llegaré mañana —dijo—. Prometeré avisar cuando sepa por dónde.

El mercader aceptó guardar la harina. [R] salió con ella a buscar información sobre los caminos.

**Resultado:** `flour_pending`; no hay harina entregada, no se consume inventario, encargo reanudable. Recuerdo: la deuda escrita. Eco: retomar desde mercado con ruta válida. No castigar una pausa real.

**Autor (reservado):** esta aventura prueba continuidad geográfica y cooperación, no un sistema económico nuevo. Toda escena de viaje consulta el grafo y puede dividirse en transiciones intermedias. Cue: mercado, mapa, sacos, horno, pan; sin simulación de transporte en tiempo real.

## Apéndice de implementación narrativa (v001a)

| Escena | Elección / condición | Texto de salida | Siguiente | Hecho |
|---|---|---|---|---|
| A03.S01 | preguntar por ayuda | S01.A | A03.S02 | flour_help_asked |
| A03.S01 | preguntar por intercambio | S01.I | A03.S02 | flour_transport_offer |
| A03.S02 | escolta y carga extra; acuerdo y ruta válidos | T.A | A03.S03A al llegar | flour_contract_pending |
| A03.S02 | tres sacos; acuerdo y ruta válidos | T.B | A03.S03B al llegar | flour_three_sacks_pending |
| A03.S02 | aplazar / ruta no válida | 03C | A03.END | flour_pending |
| A03.T | ruta interrumpida | T.P | mercado/refugio accesible | encargo pendiente |
| A03.S03A | llegada y entrega verificadas | 03A | A03.END | flour_trade_completed |
| A03.S03B | llegada y entrega verificadas | 03B | A03.END | flour_shared |
| A03.R01 | regreso con encargo pendiente | R01.P | A03.S02 | conservar estado previo |

### S01.A — Manos disponibles
—¿Quién más puede llevar un saco? —preguntó [R].
Ressa levantó una ceja.
—Los que prometieron ayudar están preparando los hornos. Pero el mercader tiene un encargo en el valle. Quizá podamos hablar con él.
### S01.I — Lo que pesa un trato
El mercader señaló un pequeño envío amarrado junto a sus sacos.
—Eso debe llegar al valle. Si me asegura que llegará seco y entero, podemos discutir la harina.
No se acepta el trato hasta comprobar capacidad, consentimiento y ruta.
### T.A — El primer tramo
Ressa ajustó el cordel de los sacos.
—Si alguno se rompe, no se lo contaremos al viento. Se lo contaremos al mercader.
Caminar por cada arista válida del grafo. Mostrar diálogos breves de descanso, consultar restricciones antes de cruzar. No narrar la llegada hasta verificarla.
### T.B — Tres sacos
Los tres sacos parecían más pequeños sobre el carro que en el mercado.
—Vamos a necesitar palabras además de harina —dijo Ressa.
Aplicar las mismas comprobaciones de ruta que T.A. No asumir un carro si el transporte no está autorizado; adaptar a porte a mano.
### T.P — La lluvia en el camino
Ressa examinó el sendero y cubrió la harina.
—Hasta aquí hemos llegado. No significa que tengamos que quedarnos aquí.
Ofrecer regreso, refugio o desvío válidos; conservar el acuerdo y custodiar la carga según estado real, sin teletransportar ni declarar la entrega.
### R01.P — El papel doblado
El mercader reconoció el papel antes que a [R].
—Todavía guardo los sacos.
Ressa volvió a extender el mapa.
—Esta vez, primero el camino.
Reanudar la negociación sin reiniciar ni duplicar el encargo. Si cambió el estado del puente, recalcular ruta.
