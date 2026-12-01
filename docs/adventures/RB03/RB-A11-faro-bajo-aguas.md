# RB-A11 · El faro bajo las aguas
Revisión 001 · Guion de papel, propuesta. Fuentes: ESTANDAR_NARRATIVO v002, NARRATIVE_V010, WORLD_ATLAS_RB_MAP_V001, DUAL_AGENCY_V012, ENCOUNTERS_V012, Volumen II.
Región: Marismas del Velo. Localidades candidatas: Embarcadero de las Juncias, Torre Hundida, Isla de los Remeros. Entrada: región, rutas y embarcación o pasarela autorizadas. Tipo: misterio, exploración de laberinto, rescate y escape. NPC: Sira, barquera que canta para recordar los canales; Nel, cartógrafo que teme el agua profunda pero desea corregir mapas; Amon, pescador que perdió sus redes y desconfía de las luces. [R] nombre de instancia. Riesgo de agua y aislamiento; no exigir buceo ni dones.

## A11.S01 · La luz de abajo
En las Marismas del Velo, las estrellas parecían nacer dos veces: primero en el cielo y después en el agua.

Aquella noche había una que no pertenecía al cielo.

Sira dejó el remo sobre la barca. Una luz blanca se desplazaba bajo la superficie, desapareciendo detrás de los juncos y volviendo a encenderse en otro lugar.

—El faro —dijo Amon—. Mi padre decía que había que seguirlo cuando uno se perdía.

—Tu padre también decía que los peces grandes sabían multiplicar —respondió Sira.

Nel no se rio. Había extendido un mapa en el embarcadero. La luz aparecía dentro de una zona marcada como tierra firme.

—Aquí hay algo mal —dijo.

Desde la oscuridad llegó el sonido de un remo golpeando madera.

### A11.S01.A · Escuchar y localizar el sonido
[R] guardó silencio. Otro golpe llegó desde el canal estrecho.
—Hay alguien ahí —dijo Sira.
Guardar a11_boat_sound; no confirmar identidad aún.
### A11.S01.B · Examinar mapa y luces
Nel trazó el recorrido de la claridad con el dedo. —No sigue el cauce que conocemos.
Guardar a11_light_course_seen; no convertir luz en ruta navegable.
### A11.S01.O · Observar
Sira alzó la lámpara. Resolver una de las opciones elegibles con motivación. S02.

## A11.S02 · El bote de la niebla
Una pequeña embarcación apareció entre los juncos. Dentro había dos viajeros. Uno levantaba un remo; el otro sujetaba una cesta empapada.

—¡Seguimos la luz! —gritó el primero.

Sira acercó la barca únicamente hasta el límite navegable. Nel señaló una pared baja que sobresalía del agua, con escalones cubiertos de musgo.

—Esa torre está en mi mapa. El canal, no.

### A11.S02.A · Guiar al bote hacia aguas conocidas
Requiere comunicación, ruta navegable y consentimiento. S03A.
### A11.S02.B · Acompañar a Sira al embarcadero lateral
Solo con embarcación, capacidad y ruta validadas; prioridad seguridad, no seguir luz desconocida. S03B.
### A11.S02.C · Señalizar desde tierra y pedir apoyo
Si señal visible, mantenerse en zona segura; búsqueda pendiente hasta rescate visible. S03C.
Si comunicación o ruta no válidas, no inventar rescate: S03C con aviso pendiente.

## A11.S03A · El remo alzado
Sira levantó la lámpara y marcó la dirección del canal conocido. El viajero del remo contestó con un gesto.
Poco después, la pequeña embarcación tocó el embarcadero. El segundo viajero saltó a tierra con la cesta.
—¿Qué llevas ahí? —preguntó Amon.
—Huevos.
Amon miró el agua. —Pues han tenido una infancia emocionante.
Resultado a11_travelers_safe solo tras llegada validada, memoria «la cesta de huevos». S04 si desean explorar después, de lo contrario END. Si no llegan, texto «La lámpara siguió ardiendo, pero la niebla volvió a ocultar el bote»; S03C.

## A11.S03B · Los escalones mojados
Sira dirigió la embarcación hacia la plataforma comprobada. El bote de los viajeros pudo seguirla solo si el recorrido era válido. Al alcanzar la plataforma, Nel vio una escalera que subía hacia una abertura de la torre.
—No es un faro como los que conozco —dijo.
La luz pasó bajo ellos. El agua dibujó líneas blancas en la piedra.
Si se valida desembarco y refugio de viajeros, registrar a11_travelers_platform_safe, no confundir con llegada a tierra firme. Si no, S03C. S04 solo si todos tienen protección y acceso interior autorizado; si no END pendiente.

## A11.S03C · La lámpara sobre el poste
Amon trajo una cuerda y una lámpara. Sira acordó con los pescadores las señales que usarían desde el embarcadero.
—No podemos seguir una luz que no conocemos —dijo.
El remo volvió a golpear madera, lejos.
Guardar a11_rescue_pending, ubicación observada y señales; no declarar viajeros fallecidos ni rescatados. END y R02.

## A11.S04 · La torre de las tres salas (laberinto)
Entrada opcional después de proteger a viajeros; acceso seco y retorno validados. La torre contiene vestíbulo, sala de reflejos y escalera lateral; son nodos locales candidatos, no geometría aprobada. Sira puede quedarse custodiando barca, Nel acompaña si acepta; no obligar compañero. El objetivo es observar y regresar, no bucear.
### A11.S04.V · Vestíbulo
La escalera terminaba en una habitación donde había marcas a la altura de las rodillas. Más arriba, otras marcas señalaban niveles distintos.
Nel acercó la lámpara. —El agua ha llegado aquí antes.
Acción: examinar marcas (a11_water_marks_seen); texto «[R] dibujó la más alta sin acercarse al borde». O elegir regresar por entrada validada: S05A.
### A11.S04.R · Sala de reflejos
Solo paso seco y abierto. En la pared había fragmentos de una superficie brillante. En uno de ellos se reflejaba la lámpara; en otro, una claridad que parecía venir de abajo.
[R] vio una línea de luz recorrer la piedra y detenerse junto a un círculo incompleto.
Acción: copiar símbolo sin tocar mecanismo (a11_tower_symbol_seen), texto «Nel cerró el cuaderno antes de que la humedad alcanzara la tinta». Si Nel ausente: «[R] guardó el dibujo antes de que la humedad alcanzara el papel». O retroceder a vestíbulo.
### A11.S04.E · Escalera lateral
Solo si descubierta desde vestíbulo y acceso válido. Un tramo de peldaños terminaba frente a un postigo abierto. Fuera se veía la plataforma.
[R] reconoció la marca que había hecho Sira junto a la barca, si estaba presente; si no, reconoció la plataforma de llegada. Guardar a11_side_exit_known.
No saltar al agua. Volver por escalera válida o avanzar a S05 si salida firme.
### A11.S04.X · El agua sube (escape, dos decisiones)
Un golpe sordo recorrió la torre. La claridad desapareció. En el vestíbulo, el agua alcanzó una de las marcas bajas.
—Es hora de salir —dijo Nel, si acompaña; si no, narrar que [R] se volvió hacia la entrada.
Evento disparado al resolver una observación relevante, no por tiempo real. Opciones visibles:
A salir por ruta principal todavía practicable, S05A.
B salida lateral conocida y firme, S05B.
C pedir apoyo compatible para proteger paso, S05B si motor valida; si no, A cuando válida o mantener última posición segura con texto «[R] se apartó del agua y buscó una salida que aún pudiera utilizar». No generar daño por espera. No diseñar configuración en la que las dos salidas queden bloqueadas involuntariamente; requisito de mapa antes de habilitar.
## A11.S05A · El farol de arriba
[R] alcanzó el aire libre y vio el farol del embarcadero. La luz bajo el agua ya no estaba. Nel apretó el mapa contra el pecho.
—Esta vez dibujaré lo que vi. Lo demás lo dejaré en blanco.
Sin Nel, [R] deja espacio en su propio dibujo.
Resultado a11_main_exit, conservar únicamente evidencias obtenidas. END.
## A11.S05B · La otra ventana
El postigo daba a la plataforma. Sira, si presente, alzó la lámpara desde la embarcación. Si no, la marca de la plataforma confirmó la salida.
[R] tocó la piedra seca. En el borde del postigo había unas pequeñas rayas, como las que se hacen para contar visitas.
Resultado a11_side_exit, torre restringida hasta inspección. No afirmar relación con A05. END.
## A11.END · Las luces que se encienden
Si viajeros a salvo y ubicación validada, Sira coloca una luz en el punto seguro acordado.
—La de abajo puede ser muy hermosa —dijo—. Esta, al menos, sabemos para qué sirve.
Si rescate pendiente: «Sira dejó el farol encendido. —Por aquí sabrán dónde estamos». No resolver rescate fuera de pantalla.
Familias: guía y retorno seguro; expedición/observación con dos salidas; aviso pendiente. Investigación opcional y rescate son hechos independientes.
## A11.R01 · La carta de navegación
Con rescate confirmado y regreso validado, Nel muestra una nueva carta con zona desconocida señalada como tal. —He mejorado el mapa. Ahora tiene más espacios en blanco.
Si torre no visitada, no dibujar interior. Guardar a11_map_return_seen.
## A11.R02 · El canal despejado
Con rescate pendiente, Sira recibe o verifica información visible. —Miremos primero desde aquí.
Reabrir S02 con ruta y posición actuales; no duplicar viajeros ni recompensas.
## Grafo
| Origen | Opción | Destino | Efecto |
|---|---|---|---|
| S01 | A/B/O | S02 | evidencia |
| S02 | guiar / acompañar / avisar | S03A/B/C | estado rescate |
| S03A/B | seguridad y permiso | S04.V | exploración opcional |
| S03A/B/C | no explorar / pendiente | END | estado real |
| S04.V | observar / retroceder / paso válido | S04.R/E o S05A | pista |
| S04.R/E | observación resuelta | S04.X | evento visible |
| S04.X | salida principal/lateral/apoyo válido | S05A/B | salida |
| S05A/B | cierre | END | memoria |
| END | regreso | R01/R02 | estado |
Cues: agua reflejada, niebla, remo, farol, corredor húmedo, postigo. Sin audio obligatorio: golpes mediante señal visual. RB02 validar laberinto y salidas; RB01 barquera, viajeros, torre; RB04 solo apoyo de protección o pista autorizado. Eco A04 si song_tower/valley: comparación de luces sin causalidad; A05 si símbolo observado real, reconocer semejanza sin confirmar identidad. Secreto: naturaleza de luz indeterminada. QA sin don, sin compañero, barco no disponible, señal fallida, salida principal cerrada, pausas y retorno. No ejecutado.
