# RB-A13 · La cosecha de las estrellas
Revisión 001 · Guion de papel, propuesta. Fuentes: ESTANDAR_NARRATIVO v002, NARRATIVE_V010, WORLD_ATLAS_RB_MAP_V001, DUAL_AGENCY_V012, ENCOUNTERS_V012 y Volumen II.
Región: Valle de Lunareth. Localidades candidatas: Huertos del Alba, Casa de las Acequias, Terrazas del Sur, Molino de las Estrellas. Entrada: región y rutas autorizadas. Tipo: investigación ambiental, puzzle de canales, acción de emergencia y celebración. NPC: Amara, agricultora que conserva variedades antiguas y teme perder la próxima cosecha; Doren, molinero orgulloso del sistema de canales; Fenn, aprendiz de riego que quiere demostrar que sabe observar; Iri, comerciante que necesita un reparto previsible. [R] nombre de instancia. Riesgo: agua, cosecha y acceso; no tiempo real, don, arma, IA ni segundo jugador obligatorio.

## A13.S01 · Las estrellas en el surco
En Lunareth, las estrellas no se miraban solamente levantando la cabeza.

Al caer la noche, los canales reflejaban el cielo entre las hileras de árboles, de manera que, desde la colina, los huertos parecían sembrados de pequeñas luces.

Amara le mostró a [R] una rama cargada de frutos.

—Mañana recogeremos estos.

Después señaló otra terraza. La tierra allí tenía grietas.

—Si llega el agua.

En el molino, Doren discutía con Fenn. El muchacho sostenía una tablilla manchada de barro.

—El canal de abajo está lleno —dijo Fenn—. El de arriba, vacío.

—El agua siempre baja —respondió Doren.

Fenn miró la tablilla.

—Eso es precisamente lo que intento decirte.

### A13.S01.A · Preguntar a Amara por el huerto
Amara tomó una hoja seca.
—No todos los árboles necesitan lo mismo. Si regamos todos por igual, perderemos unos por sed y otros por exceso.
Guardar a13_crop_needs_testimony; no atribuir rendimientos.
### A13.S01.B · Examinar registro de Fenn con permiso
Fenn mostró tres marcas de nivel. —Aquí cambió después de que empezara a temblar la rueda.
Guardar a13_level_records_seen; no afirmar causa.
### A13.S01.O · Observar
[R] comparó las terrazas mientras Doren revisaba la rueda. Resolver A/B válida según intención. S02.

## A13.S02 · La casa de las acequias
La casa estaba construida sobre una antigua plataforma de piedra oscura. Bajo el suelo, el agua discurría por tres canales; en la pared había piezas de metal unidas a ruedas de madera más recientes.

Iri aguardaba junto a la puerta con una lista de entregas.

—Si no sabemos cuánto se podrá cosechar, no puedo hacer promesas a otros pueblos.

Doren señaló la rueda del molino.

—Primero encontramos qué falla. Luego discutimos las promesas.

Fenn extendió un dibujo. Había marcado tres puntos de observación: entrada del agua, reparto y retorno. No conocía todos los pasos del sistema antiguo.

### A13.S02.A · Inspeccionar entrada del canal
Solo borde seco y autorización. S03.I.
### A13.S02.B · Inspeccionar reparto desde pasarela
Solo pasarela firme y acceso permitido. S03.D.
### A13.S02.C · Hablar con usuarios del agua
Desde zona segura, Amara e Iri presentan necesidades y acuerdos. S03.U.
Si inspección no elegible: S03.U. No tocar maquinaria ni entrar en canales.

## A13.S03 · Tres caminos del agua (puzzle)
Cada punto de observación entrega una evidencia, no una solución automática. Dos acciones por pantalla; se puede consultar otro punto accesible antes de decidir. Visita repetida no duplica hechos. Si se decide con evidencia parcial, opciones técnicas no comprobadas se ocultan.
### A13.S03.I · La entrada
El agua llegaba hasta la primera piedra del canal. Hojas y ramas se acumulaban en una rejilla lateral.
—Hay corriente —dijo Fenn—. Y algo la está desviando.
Guardar a13_inlet_flow_seen. No asegurar que limpiar rejilla resolverá reparto.
### A13.S03.D · La rueda de reparto
Desde la pasarela, [R] vio que una compuerta de madera permanecía inclinada. La rueda se movía, pero no en la misma dirección que la pieza unida a ella.
Doren dejó de hablar. —Eso no debería ocurrir.
Guardar a13_gate_fault_seen. No tocar pieza hasta revisión de seguridad.
### A13.S03.U · La lista de Amara
Amara colocó una semilla junto a cada nombre de la lista. Iri desplazó dos de ellas hacia el día siguiente.
—Puedo aplazar estas entregas —dijo—. Pero necesito saber qué prometemos realmente.
Guardar a13_water_priorities_known; consentimientos y recursos aún sujetos a acuerdo.
### A13.S03.X · Un ruido bajo el molino
Después de al menos una observación relevante, cuando el Raider elige finalizar la inspección (acción siempre visible desde un punto seguro), se dispara una emergencia visible: la rueda se sacude y una tabla se desprende. El agua rebosa hacia un camino bajo. Fenn se encuentra junto a la salida de la pasarela, si la escena y posición lo permiten; de lo contrario está en zona segura.
—¡Apartaos del canal! —gritó Doren.
No suponer atrapamiento si Fenn no está allí. S04.

## A13.S04 · La rueda de las estrellas (encuentro ambiental)
Fase 1: asegurar personas, zona firme y salida; no abrir compuertas sin revisión.
### A13.S04.A · Guiar a quienes estén en peligro
Si Fenn está en pasarela y salida segura: «[R] señaló el extremo firme. Fenn avanzó sin apartar los ojos de la tabla que faltaba». Si ya está a salvo: «Fenn hizo una señal desde el camino. [R] se aseguró de que nadie más se acercara al borde». Guardar a13_people_safe solo si todos los presentes verificados.
### A13.S04.B · Proteger el paso con ayuda compatible
Solo efecto autorizado, posición y coste válidos; éxito: «La sacudida no alcanzó el punto por el que salió Fenn» si ese fue el efecto; adaptar al resultado real. Fallo: «Doren levantó el brazo. —No por ahí». Usar A si salida válida o C.
### A13.S04.C · Retirar grupo y cerrar acceso
«Doren indicó el camino alto. La rueda siguió golpeando mientras los viajeros alcanzaban tierra firme». Solo tras evacuación válida. Guardar a13_access_closed. Si no hay ruta válida, mantener última posición segura y consultar opciones autorizadas; no penalizar espera.
Fase 2 (S05): únicamente cuando la seguridad está confirmada. No resolver fallo durante ausencia.

## A13.S05 · El agua que alcanza
Amara llevó un cuenco de agua a la mesa de Doren. Colocó alrededor tres platos.
—Tenemos esto —dijo, señalando el cuenco—. Y tres lugares que lo necesitan.
Doren miró los platos.
—No podemos hacer más agua.
—Pero podemos decidir por dónde va la que tenemos.
Fenn extendió la tablilla. El muchacho había dejado espacios vacíos donde no conocía el nivel.

### A13.S05.A · Restablecer reparto parcial
Requiere a13_inlet_flow_seen y a13_gate_fault_seen, diagnóstico validado por técnico local, aislamiento/seguridad, herramienta y consentimiento. No detallar mecanismo no diseñado. No exigir magia. Solo si motor permite reparación parcial. S06A.
### A13.S05.B · Reparto temporal acordado
Requiere recursos de agua existentes, a13_water_priorities_known, rutas de distribución y usuarios que consienten. No crear agua ni reducir derechos por texto. S06B.
### A13.S05.C · Mantener zona cerrada y organizar apoyo
Viable aunque falte evidencia técnica; apoyo voluntario y real. S06C.
Si seguridad no confirmada, no ofrecer reparación; conservar S04 pendiente y acceso cerrado. No declarar cosecha perdida por pausa real.

## A13.S06A · El primer surco
Después de la revisión y el trabajo autorizado, el agua volvió a llegar a una parte de las terrazas. Fenn se agachó junto al primer surco.
—¡Está llegando!
Doren miró el registro.
—A este. Todavía falta comprobar los demás.
Amara llevó un fruto al aprendiz.
—Come. No se puede medir todo con la barriga vacía.
Resultado a13_partial_flow_restored, solo canales comprobados, resto pendiente; memoria «el primer surco». No afirmar cosecha completa ni mecanismo ancestral reparado.

## A13.S06B · Las semillas sobre la mesa
Los agricultores acordaron qué terrazas recibirían agua y cuáles esperarían. Iri actualizó las entregas aceptadas. Fenn anotó cada decisión en la tablilla.
—¿Y si mañana cambia el nivel?
Amara le señaló el cuenco.
—Mañana volveremos a mirar.
Resultado a13_water_sharing_pact; distribución limitada, promesas revisadas; memoria «las semillas sobre la mesa». No inventar cantidades ni cosecha asegurada.

## A13.S06C · El molino en silencio
Doren cerró el acceso al molino. En los huertos, Amara recogió solo lo que estaba disponible, sin prometer más de lo que tenía.
Fenn se acercó con la tablilla.
—¿He hecho algo mal?
Doren tomó el papel y lo examinó.
—Has visto algo antes que yo. Eso no es poco.
Resultado a13_mill_review_pending, cierre y cosecha incierta; memoria «lo que vio Fenn». Permite volver.

## A13.END · Una noche en Lunareth
Si cosecha parcial o reparto acordado y alimentos disponibles, algunos vecinos prepararon una mesa junto a los canales. Si cierre pendiente, la mesa fue pequeña y ofreció únicamente lo que ya había.
Iri colocó una lámpara en el centro.
—El año que viene, espero tener una lista menos complicada.
Amara soltó una carcajada.
—Entonces no te dediques al comercio.
[R] miró el cielo reflejado en el agua que aún discurría por los canales visibles. No todas las estrellas estaban en el mismo lugar. El valle, sin embargo, tenía todavía luz.
No forzar festival ni declarar éxito total. Tres familias de desenlace: reparación parcial, pacto temporal, cierre pendiente.

## A13.R01 · El cuaderno de Fenn
Con reparación parcial o pacto, Fenn muestra niveles nuevos solo tras observación validada.
—Esta vez he dejado una columna para lo que no sé.
Doren se asoma por encima de su hombro.
—Esa es la más difícil de llenar.
Registrar a13_followup_observation solo con datos de juego verificados; actualiza estado material, no reescribe memoria.
Con a13_mill_review_pending: «Doren dejó la llave sobre el banco. —Cuando sepamos que es seguro, abriremos». Retomar S02/S05 según seguridad y evidencia.
## A13.R02 · La fiesta de los frutos
Evento opcional único tras cosecha confirmada, acuerdo de participantes y ruta válida. Amara reparte frutos disponibles, Fenn cuenta las luces y Iri intenta calcular cuántas lámparas se han encendido.
—No se venden —dice Amara.
—No estaba vendiéndolas —responde Iri—. Estaba admirando su inventario.
[R] puede quedarse a conversar o descansar, sin recompensa obligatoria. Si no hay cosecha confirmada, no aparece; no hacer de festival recompensa por una sola opción.
## Grafo
| Origen | Opción | Destino | Hecho |
|---|---|---|---|
| S01 | A/B/O | S02 | evidencia |
| S02 | entrada / reparto / usuarios | S03.I/D/U | pista |
| S03 | otra observación válida | S03.I/D/U | pista única |
| S03 | finalizar inspección tras una observación | S04 | emergencia visible |
| S04 | evacuación/protección validada | S05 | seguridad comprobada |
| S04 | no salida válida | pausa segura | pendiente |
| S05 | reparación parcial | S06A | a13_partial_flow_restored |
| S05 | reparto acordado | S06B | a13_water_sharing_pact |
| S05 | cierre/apoyo | S06C | a13_mill_review_pending |
| S06A/B/C | cierre | END | recuerdo |
| END | regreso / cosecha confirmada | R01/R02 | estado actual |
Cues: canal en varios estados, rueda, salpicadura, frutos, tablilla, lámparas. Reusar capas de agua y luz A11/A09. RB02 rutas y pasarela, RB01 actores y molino, RB04 protección compatible. Eco A03 si flour_trade_completed/shared: recordar acuerdo y límites de provisiones; si no, ninguno. Eco arquetipo de semillas solo con recuerdo de instancia conocido, no revelar arco personal. Autor: no explicar la plataforma antigua, no resolver origen de Trama. QA: evidencia insuficiente, fallo de protección, Fenn ausente, sin herramienta/don/IA/red/segundo jugador, consentimiento no disponible, cosecha no confirmada, retorno idempotente. No ejecutado en hardware.
