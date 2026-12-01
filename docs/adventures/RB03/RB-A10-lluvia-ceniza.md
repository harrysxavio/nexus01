# RB-A10 · La lluvia sobre la ceniza
Revisión 001 · Guion de papel, no canon definitivo. Fuentes: ESTANDAR_NARRATIVO v002, NARRATIVE_V010, WORLD_ATLAS_RB_MAP_V001, DUAL_AGENCY_V012, ENCOUNTERS_V012 y Volumen II.
Región: Yermos de Ashkar. Localidades candidatas: Umbral de las Brasas, Camino de los Vasos, Refugio de la Piedra Hueca. Entrada: región descubierta, caravana presente, ruta y refugios validados por RB02. No exige haber jugado otra aventura. Riesgo: exposición, pérdida de carga y encuentro con criaturas; sin temporizador real. [R] nombre de instancia. NPC: Sada, arriera que colecciona tazas y teme dejar a alguien atrás; Bren, cocinero que quiere entregar un saco de especias a su familia; Orel, explorador que detesta las rutas que no conoce. El jugador puede viajar solo con NPC, no requiere red, arma, don ni IA.

## A10.S01 · La taza azul
Sada llevaba seis tazas en una caja destinada, según el cartel, a herramientas imprescindibles.

—¿Por qué seis? —preguntó [R].

—Porque la séptima se rompió.

Más allá del campamento se extendían los Yermos. El viento levantaba polvo gris alrededor de unas columnas de metal que parecían haber sido dobladas por el peso de una montaña. Entre ellas avanzaban las sombras de los carros.

Bren cerró el último saco y se limpió las manos en el delantal.

—Si llegamos antes de que se acabe la harina, mi hermana hará una cena como es debido.

Orel miró el cielo.

—Va a llover.

Sada levantó la vista. En aquel lugar, una nube era motivo suficiente para abandonar cualquier conversación.

### A10.S01.A · Consultar al explorador
—¿Tenemos refugio?
Orel mostró dos marcas en el mapa. —Uno conocido y otro que vi desde lejos. No los confundas.
Guardar a10_known_shelter_hint; solo revelar destino conocido autorizado.
### A10.S01.B · Revisar la carga con Sada
Sada ajustó las correas. —Los víveres van arriba. Las tazas, donde no puedan hacer daño a nadie.
Guardar a10_load_checked; ningún recurso creado.
### A10.S01.O · Observar
[R] contempló las nubes mientras los demás discutían. Resolver A/B elegible por intención. No conceder ambas evidencias sin acción.
Todas llegan a S02 tras aceptar viaje y comprobar ruta. Si no acepta: S01.P.
### A10.S01.P · La despedida
—Nos encontraremos en algún camino —dijo Sada—. Siempre ocurre.
No partida del Raider ni consecuencias para la caravana fuera de pantalla. Libre; retorno R02.

## A10.S02 · El cielo de barro
La primera gota dejó un círculo oscuro sobre la manga de [R]. La segunda cayó dentro de la taza que Bren utilizaba para medir la harina.

—Ya tenemos sopa —dijo.

La lluvia se hizo espesa. El polvo del camino se convirtió en barro, y una rueda se hundió hasta el eje. Sada ordenó detenerse. Orel señaló la senda de regreso y una elevación de piedra al otro lado del terreno blando.

Desde las columnas llegó un silbido. Tres figuras de lomo bajo aparecieron entre las cortinas de agua. Una llevaba en el hocico un trozo de cuero del carro.

### A10.S02.A · Reagrupar y retroceder
Solo ruta de regreso abierta, grupo acepta y posición segura. Ir S03A. No exigir don.
### A10.S02.B · Proteger la caravana y moverla hacia piedra firme
Si existe paso validado, capacidad de carga y apoyo aceptado; coste de esfuerzo según motor. Ir S03B.
### A10.S02.C · Asegurar posición y observar
Si refugio cercano o cobertura firme realmente disponible; no declarar salida antes de comprobarla. Ir S03C.
Si ninguna ruta válida, detener avance en última posición segura, ofrecer ayuda autorizada y pausa. Texto: «Sada alzó la mano. —Aquí. Nadie da otro paso hasta saber dónde pisa». No infligir daño por espera del jugador.

## A10.S03A · Lo que cabe en una mano
Sada hizo una señal. Los viajeros trasladaron los víveres que podían llevar y marcaron la rueda hundida. Una de las criaturas se acercó al carro vacío y olfateó el cuero. Nadie la siguió.

Al alcanzar el refugio de partida, Bren dejó un saco en el suelo.

—Mi hermana dirá que he llegado tarde.

—Dile que has llegado —respondió Sada.

Si la carga no puede trasladarse entera, guardar solo pérdida o depósito autorizado y ubicación; no afirmar que el carro vuelve con ellos. Resultado a10_returned_safe, entrega pendiente; memoria «lo que cabe en una mano». END.

## A10.S03B · Los dientes de la tormenta (encuentro por fases)
Fase 1: las criaturas rodean el carro inmóvil. La lluvia borra huellas. Orel grita: —¡Quieren los sacos que huelen a comida! No confirmar motivación como hecho.
Acciones:
- B1: proteger al grupo y despejar salida con posiciones y NPC válidos. Texto: «[R] se interpuso entre Bren y el carro. Sada hizo retroceder a los viajeros hacia la piedra. Las figuras se detuvieron cuando el espacio quedó libre». Si no hay protección válida, ir A si regreso abierto o C.
- B2: distraer con un objeto permitido, sin usar provisiones del jugador sin autorización. Texto: «Bren agitó un paño impregnado de especias y lo dejó en la dirección opuesta al sendero. Una de las figuras giró la cabeza. Orel aprovechó el espacio para indicar la marcha». Solo resultado validado; si falla, texto «Las figuras no se movieron. Orel bajó el brazo», volver a B1/C o retirada.
- B3: técnica defensiva o poder compatible de catálogo, si coste y objetivo autorizados; resultado exitoso se narra como protección concreta observada, no ataque nuevo. Texto base: «El avance de la criatura se detuvo lo suficiente para que Sada condujera al grupo fuera de su alcance». Si falla, usar texto de retirada/cobertura.
Fase 2: alcanzar la piedra firme. Si ruta segura, traslado de personas y carga validado:
Las ruedas volvieron a tocar terreno duro. Sada no celebró hasta contar a todos. Bren abrió la caja de herramientas imprescindibles y sacó la taza azul.
—¿Té?
Orel miró la lluvia. —Primero ponle techo.
Resultado a10_convoy_sheltered, estado real de personas/carga, refugio alcanzado; continuar a S04 si viaje válido, si no END con entrega pendiente. Si traslado no es válido: S03C.

## A10.S03C · La piedra hueca
El viento pasó por encima de la roca y dejó, por primera vez, un pequeño espacio de silencio.

Sada contó los nombres de los viajeros. Bren repartió comida únicamente de las provisiones disponibles. Orel hizo una marca en el mapa.

—No me gusta este camino.

—Entonces dibújalo bien —respondió Sada—. Alguien más querrá evitarlo.

Resultado a10_waiting_shelter, situación pendiente, memoria «un espacio de silencio». No avanzar tormenta fuera de pantalla. END o reanudación R02.

## A10.S04 · El último carro
Cuando la ruta de salida fue validada y la caravana llegó al destino, Bren buscó una puerta de color verde. Antes de llamar, se volvió hacia [R].
—Si pregunta, nunca hemos perdido el camino.
Desde dentro alguien gritó: —¡Bren! ¿Otra vez?
Sada soltó una carcajada.
Resultado a10_delivery_confirmed solo tras llegada y entrega real; memoria «la puerta verde». No exigir carga completa: si falta, Bren explica qué quedó atrás y registra entrega parcial sin inventar reposición.

## A10.END · Las tazas que quedan
Sada colocó las tazas disponibles sobre una superficie firme.
—Las cosas se rompen —dijo—. Los caminos cambian. Lo importante es saber quién sigue aquí.
Si todos están presentes y verificados, añadir «Y aquella vez, todos pudieron tomar té». En otro caso, no afirmar recuento favorable.
Tres familias: regreso, continuación con refugio, espera. Entrega confirmada es estado posterior, no premio automático.
## A10.R01 · Una nueva taza
Si entrega confirmada y regreso al encuentro validado:
—Esta es la séptima —dijo Sada mostrando una taza de barro—. Es fea, pero ya ha sobrevivido a un viaje.
Si no hay entrega, no mostrar R01. Guardar recuerdo de retorno una vez.
## A10.R02 · El mapa seco
Con a10_waiting_shelter o a10_returned_safe, Orel despliega el mapa. —Ahora sabemos dónde no ir. Veamos dónde sí.
Recalcular rutas, retomar S02 o S04 según posición y estado; no duplicar cargas ni teletransportar.
## Grafo
| Origen | Opción | Destino | Hecho |
|---|---|---|---|
| S01 | A/B/O, viajar válido | S02 | evidencia |
| S01 | no viajar | S01.P | ninguno |
| S02 | regreso | S03A | a10_returned_safe |
| S02 | proteger/avanzar | S03B | encuentro |
| S02 | esperar seguro | S03C | a10_waiting_shelter |
| S03B | protección válida y avance | S04 o END | a10_convoy_sheltered |
| S03B | retirada/cobertura | S03A/C | según posición |
| S04 | entrega validada | END | a10_delivery_confirmed |
| END | retorno confirmado / pendiente | R01/R02 | memoria |
Cues candidatos: lluvia gris, carros, rueda, polvo, siluetas, resplandor defensivo solo autorizado, taza. Arte RB01 y rutas RB02 pendientes, poderes RB04 por catálogo. Eco A06 si cuadrilla localizada: recuerdo de reagruparse, no afirmar rescate. Autor: columnas no revelan origen. QA de papel: rutas ordinarias, no daño por pausa, carga parcial, fracaso de distracción, sin arma/red/IA/don, regreso válido y memoria. No probado en motor ni placa.
