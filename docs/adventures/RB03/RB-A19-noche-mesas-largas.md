# RB-A19 · La noche de las mesas largas
Revisión 001 · Guion de papel, canon candidato. Volumen III.
Fuentes: ESTANDAR_NARRATIVO, RB-A03, RB-A04, RB-A16, PILOT_V010, WORLD_ATLAS_RB_MAP_V001, ELDRATH_LOCATION_CATALOG_V001, ENVIRONMENT_VISUAL_QA_STANDARD_V001, IDENTITY_V07, VOICE_V010, DUAL_AGENCY_V012.
Región: Encrucijada de Eldrath. Nodo linternas (Valle de las Mil Linternas); plaza comunitaria de casas y huertos, escenario interno candidato. Acceso por campamento, vado o puente según aristas descubiertas y estado. No confundir con Valle de Lunareth. Entrada: valle accesible, evento de celebración disponible por calendario ficticio o acto visible, Lume y vecinos disponibles; no fecha real, no requisitos de aventura previa. Si amenaza local vigente impide reunión, ofrecer visita tranquila y reactivar evento solo cuando situación lo permita. Tipo: vida cotidiana, vínculos y recuerdos, sin combate, recompensa obligatoria ni decisión moral correcta. NPC: Lume (cuidadora de faroles), Ressa y Basto solo si presencia verificada y consentimiento; vecinos voluntarios. [R] nombre variable, [C] otro Raider solo si llegada/presencia confirmada y evento compartido consentido.

## A19.S01 · Las cosas que caben en una mesa
La primera mesa llegaba desde la puerta de Lume hasta el borde del huerto. La segunda era demasiado corta y la tercera cojeaba de una pata.

—Esta tiene una historia —dijo Lume, señalando la tercera.

Un vecino se agachó para poner una piedra debajo.

—Ahora tiene también cuatro patas.

[R] había llegado al valle cuando los vecinos empezaban a sacar bancos y sillas a la calle. De las ventanas colgaban faroles de papel. Había uno vacío junto a la puerta de Lume, todavía sin encender.

—¿Celebráis algo? —preguntó el Raider.

Lume miró las mesas.

—Que hemos podido ponerlas.

Si flour_trade_completed o flour_shared de A03, y el Raider estuvo presente en la entrega, insertar «Reconoció a los panaderos y recordó los sacos de harina que habían llegado al valle». No deducir alimentos de esa entrega sin inventario vigente; si flour_pending, no afirmar llegada. Si A04 jugada y song_tower/song_valley, Lume puede saludar por la canción; de lo contrario «Soy Lume. Si no encuentras silla, pregunta por la casa de la esquina». No suponer relación anterior.

### A19.S01.A · Ayudar a preparar la mesa
Lume le tendió un paño.
—Las tazas aquí. Los platos allí. Y si alguien te dice que las sillas se ordenan por altura, mándalo a hablar conmigo.
Acción válida con objetos de escena autorizados; no consume inventario. Guardar a19_table_prepared.
### A19.S01.B · Sentarse a conversar
Lume señaló un banco cerca del huerto.
—No todos tienen que hacer algo. Algunos ya han hecho bastante camino.
Guardar a19_sat_with_lume, encuentro conversacional sin coste.
### A19.S01.C · Descansar o marcharse
«[R] agradeció la invitación. Lume hizo una seña hacia el refugio. —La mesa seguirá aquí mientras tengamos ganas de conversar». Si elige descansar, ruta/servicio válidos y autonomía; si se marcha, libre sin penalización. No obligar evento ni marcarlo completo.
A/B → S02; C → libre/R01.

## A19.S02 · Las historias del camino
La tarde fue perdiendo color. Los faroles empezaron a encenderse, primero los de las puertas y después los que colgaban sobre las mesas. Lume dejó el farol vacío donde estaba.
—Siempre queda uno sin encender hasta que alguien se acuerda de un viajero —dijo.
No tiene relación obligatoria con la cuarta nota de A04 ni con faroles verdes del puente.

### Variantes de compañía (seleccionar solo actores presentes)
- Si Basto presente y conoce al Raider: «Basto examinó la silla. —Esta es mucho mejor que la piedra del campamento». Solo si la escena de las piedras de A16 fue vivida por ambos y está confirmada; si no, «—Una silla excelente. Lo digo con autoridad: he conocido muchas piedras».
- Si Basto presente pero no conocido: «—Me llamo Basto. Si alguien te ofrece una silla con una historia, comprueba primero las patas».
- Si Ressa presente y conoce al Raider: saluda por recuerdo compartido verificable (piloto, A03 o A16). Si ninguno, «Ressa acercó una jarra a la mesa. —¿Te sirvo?». Si no presente, omitir.
- Si [C] presente y consentimiento compartido: «[C] se acercó a la mesa. Lume apartó un plato. —Aquí cabe otro». Si recuerdo conjunto real A16, «La última vez no pudimos acabar la cena», dicho por quien lo vivió y con estado compatible. Sin encuentro conjunto previo, presentación ficticia, no inventar parentesco ni conocimiento.
- Si ningún acompañante, Lume y vecinos sostienen toda la escena. Nunca simular otro jugador.
S03.

## A19.S03 · Una historia para el farol
Un vecino dejó sobre la mesa un trozo de papel y una pluma.
—No hace falta escribir el nombre —dijo Lume—. Basta con recordar a alguien o algún lugar.

Acciones opcionales; el Raider expresa su intención según personalidad, no pedir al Guía datos reales.
### A19.S03.A · Contar un recuerdo
Elegir solo memoria ficticia autorizada de su instancia. Si hay varias, ofrecer temas disponibles sin revelar secretos. Texto por contexto:
- Piloto y rescate confirmado: «[R] contó cómo una cuerda había cambiado el destino de un viajero. Basto, si presente y era el rescatado, levantó su taza. —Y de una tortuga, para ser exactos». Si Basto ausente, Lume escuchó sin interrumpir.
- A01 con letters_consent/guarded: «[R] habló de una silla junto al fuego y de una posada donde a veces alguien esperaba». No revelar carta privada ni quién la escribió.
- A15 boss_defeated/contained: «[R] habló de una manta que servía de bandera. No hizo falta contar cada golpe para que los vecinos comprendieran por qué recordaba la puerta».
- A16 camp_defended/evacuated/retreat: «[R] recordó una olla, cuatro piedras y una cena interrumpida». Solo mencionar pérdida o rescate si hecho real; si olla perdida, no decir que sobrevivió.
- Sin memoria elegible: «[R] habló del camino que acababa de recorrer, de la luz en las ventanas y del banco que Lume había ofrecido. A veces una historia no necesitaba empezar mucho antes».
Guardar a19_story_shared con ID de memoria autorizada o recuerdo de llegada, nunca texto personal del Guía. S04.
### A19.S03.B · Escuchar
Lume apoyó los codos sobre la mesa.
—Mi abuela decía que un farol no se enciende para que lo vea quien lo sostiene.
Un vecino contó una anécdota sobre un camino equivocado y una cesta de manzanas. No era una pista ni una lección: todos rieron cuando llegó a la parte de la cesta.
Guardar a19_story_listened. S04.
### A19.S03.C · Guardar silencio y disfrutar
[R] observó las luces reflejadas en las jarras. Nadie le pidió que explicara su silencio. Lume dejó un plato cerca, si comida disponible y servicio aceptado.
Guardar a19_quiet_evening. S04.

## A19.S04 · La voz del Raider (variación de frase, no nueva elección)
Después de la acción S03, Lume pregunta si le gustaría regresar algún día. El Raider puede responder según su intención y memoria; ejemplos clásicos por arquetipo, con modificadores de instancia pendientes:
- Argéntea (Saeryn referencia): —Sí. Me quedan más preguntas que caminos dibujados.
- Jade (Maelor): —Me gustaría escuchar el río cuando haya menos voces.
- Obsidiana (Kaedra): —Si hace falta una mano, avísame. Y si no, también.
- Albo (Orven): —Anotaré el nombre del valle. La silla no necesita número.
- Bambú (Tovan): —Creo que aquí el té sabe mejor cuando se enfría entre conversaciones.
- Bermejo (Rhydan): —Volveré cuando pueda. Gracias por el sitio.
- Nival (Elira): —Dejaré un hueco en el mapa para los caminos que aún no conozco.
- Silvestre (Siven): —Los caminos que llevan a una mesa son mis favoritos.
- Duna (Neris): —La próxima vez vendré antes de que alguien se quede con mi silla.
Si Raider no quiere comprometer regreso: «—No sé por dónde me llevará el camino. Pero recordaré esta mesa». Si prefiere callar: «[R] sonrió y acercó la taza». No imponer promesa ni voz por casta. No introducir estos nombres como identidad fija.

## A19.END · El farol que quedaba
Cuando las conversaciones empezaron a apagarse, Lume se acercó al farol vacío. Si alguien compartió recuerdo y desea encenderlo, lo enciende con permiso; si no, Lume puede hacerlo por su propio recuerdo o dejarlo apagado.
Si se encendió: «El farol se iluminó y el viento movió el papel. Al otro lado del valle, las casas parecían más próximas de lo que estaban».
Si quedó apagado: «El farol vacío se meció junto a la puerta. No todas las luces tenían que encenderse aquella noche».
[R] se levantó cuando quiso. No hubo anuncio de victoria, ni tesoro, ni un nuevo encargo. Solo un lugar en el mundo al que ya sabía cómo regresar.
Guardar a19_evening_seen y variante story_shared/listened/quiet; tres formas de vivir el encuentro, no finales de combate. No conceder afinidad, XP, provisiones o curación por texto; servicios de comida/descanso solo con reglas y recursos válidos.
## A19.R01 · Una silla reservada
Si evento completado y Lume disponible, visita cotidiana no repetición de festival:
- recuerdo compartido: «Lume señaló el banco. —Me acuerdo de la historia que nos contaste».
- escuchó: «—Hoy tengo otra historia, si te apetece».
- silencio: «—Hay sitio junto al huerto. No hace falta hablar».
Si no completó, saludo nuevo o reanudación autorizada en S01. Si valle restringido, no simular visita: pausa o destino alternativo. No prometer festival recurrente por reloj real.
## Grafo
| Origen | Acción | Destino | Estado |
|---|---|---|---|
| S01 | preparar/sentarse | S02 | intención |
| S01 | descansar/marcharse | libre/R01 | no completar |
| S02 | compañía validada o local | S03 | actores |
| S03 | contar/escuchar/silencio | S04 | memoria |
| S04 | frase compatible / silencio | END | sin promesa obligatoria |
| END | visita posterior | R01 | diálogo contextual |
RB02: linternas, plaza candidata, rutas y servicios existentes; no añadir aristas. Día y noche de misma plaza, cambios de iluminación y faroles como capas, bancos no bloquean paso sin validación. RB01: reutilizar Lume/Ressa/Basto si aprobados; caminar, sentarse, gesto taza/lectura; si no disponibles, requerimiento pendiente, no afirmar recursos. RB04: sin poder requerido. Autor: no revelar secretos ni resolver origen del símbolo. QA de papel: sin aventuras previas, puente cerrado, comida no disponible, NPC ausentes, compañero no confirmado, recuerdo privado, silencio, ausencia real, nueve voces de muestra y consentimiento; variantes de instancia y lectura física pendientes. No prueba ejecutada.
