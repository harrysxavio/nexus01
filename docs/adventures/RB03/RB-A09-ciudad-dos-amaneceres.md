# RB-A09 · La ciudad que amanece dos veces
Revisión 001 · Guion de papel. Volumen II: Allí donde termina el mapa.

## Ficha
Región: Bastión de Valdren. Localidades candidatas: Plaza del Primer Sol, Mirador de las Grullas, Pasaje de los Postigos. Tipo: misterio urbano, puzzle de observación, dilema cívico, desenlace atmosférico. Entrada: región y ciudad conocidas, acceso válido. NPC: Hessa, panadera que detesta madrugar dos veces; Teren, vigilante del mirador, defensor de las costumbres; Alis, vidriera que quiere comprender por qué algunas ventanas se iluminan antes del sol. Aventura independiente; A04 puede aportar eco, nunca requisito. Sin IA, don, arma, conexión ni segundo jugador.

## A09.S01 · El desayuno de las cinco
El sol salió a las cinco, y a las cinco y cuarto volvió a salir.

La primera vez, [R] despertó con el sonido de los carros. La segunda, con el de una panadera que discutía con su reloj.

—No pienso hornear otros doce panes —decía Hessa—. Que el cielo se ponga de acuerdo.

[R] salió a la calle. Sobre los tejados brillaba una claridad dorada que no proyectaba las sombras hacia el mismo lado que el sol.

Alis, la vidriera, estaba sentada en el escalón de su taller. Había colocado tres trozos de vidrio frente a ella.

—Mira el azul —dijo.

[R] miró.

—Ahora el amarillo.

La luz tembló sobre el adoquín y desapareció.

—Lleva ocurriendo toda la semana —dijo Alis—. Los mercaderes empiezan a discutir sobre a qué amanecer corresponde la apertura del mercado.

Hessa salió con una bandeja.
—Al primero en que haya pan.

### A09.S01.A · Preguntar a Alis por las sombras
Alis dibujó dos líneas en un papel.
—La luz de verdad llega de allí. La otra toca primero las ventanas altas.
Guardar a09_light_direction_seen.
### A09.S01.B · Escuchar a Hessa
—Ayer tres carros llegaron cuando todavía no tenía nada en el horno. Hoy llegaron seis.
Hessa partió un pan por la mitad.
—No me importa qué sea esa luz. Me importa que todos acordemos cuándo empieza el trabajo.
Guardar a09_schedule_testimony.
### A09.S01.O · Observar
El Raider observa según intención y adquiere una de las evidencias elegibles. No inferir origen. S02.

## A09.S02 · La hora de las grullas
Teren estaba en el Mirador de las Grullas, ajustando una bandera. Bajo las piedras del mirador asomaba una superficie oscura, semejante a las alas cerradas de un insecto.

—La luz llega desde aquí —dijo Alis.

Teren frunció el ceño.
—La luz lleva siglos llegando desde aquí. Mi bisabuela decía que el Bastión tenía un segundo sol para los días difíciles.

—¿Y también decía que había que abrir el mercado dos veces?

—Mi bisabuela no discutía con panaderas.

Alis colocó una hoja de papel en el suelo. Dibujó tres lugares: el mirador, la plaza y el pasaje. Cuando la luz volviera, podrían comparar dónde aparecía primero.

### A09.S02.A · Observar desde el mirador
Requiere acceso público seguro y Teren de acuerdo. S03.M.
### A09.S02.B · Observar desde plaza y pasaje
Requiere desplazamientos permitidos y, si hay observadores adicionales, consentimiento. Una sola persona puede observar desde la plaza. No simular simultaneidad entre puntos si no hay acompañantes. S03.P.
### A09.S02.C · Aplazar
Siempre posible.
Hessa dejó un pan envuelto junto al cuaderno.
—Investigad cuando queráis. Pero comed antes.
Guardar a09_study_pending. Libre; R01 permite regresar. No perder oportunidad por tiempo real.

## A09.S03 · Tres superficies y una sombra
Puzzle con dos acciones grandes por página; observación manual, sin temporizador. No exige acertar trivia. El Raider conoce únicamente lo observado.
### A09.S03.M · La lámina
Desde el mirador, [R] vio que una lámina oscura giraba lentamente sobre un eje antiguo. Al moverse, enviaba luz hacia una de las fachadas del Bastión.
Teren bajó la bandera.
—Eso no suele moverse tanto.
Alis marcó una línea en el papel.
Guardar a09_mirror_motion_seen. No tocar mecanismo.
### A09.S03.P · El dibujo del adoquín
En la plaza apareció una mancha de luz que subió por una pared y se perdió en el techo. Después se iluminó la ventana de Hessa.
—¡Ahora! —gritó la panadera desde dentro.
[R] anotó el orden visible. Si hay observador aceptado en el pasaje, incorporar su testimonio en diálogo; de lo contrario solo lo observado desde plaza.
Guardar a09_light_order_seen.

### A09.S03.1 · Contrastar con el sol
El Raider y Alis compararon las sombras del sol con el recorrido de la segunda claridad.
—No vienen del mismo sitio —dijo la vidriera—. Eso ya podemos decirlo.
Guardar a09_different_directions si ambas observaciones verificadas; si no, texto «Todavía nos falta mirar desde otro sitio».
### A09.S03.2 · Preguntar a Teren por el mirador
Teren sacó una tablilla de su caseta.
—Aquí se anotaban los días en que la luz alcanzaba el pasaje. Mi padre dejó de hacerlo. Decía que ya no ocurría.
Alis señaló una marca reciente en el borde de la piedra.
—Entonces ha cambiado algo.
Guardar a09_old_light_record, pista autorizada por Teren. No demostrar causa.
Siguiente S04. Permitir volver a observación si falta dato; no obligación de completar ambas.

## A09.S04 · Una ciudad, dos relojes
En la plaza, Hessa había colocado un reloj de arena junto a una cesta.

—La luz del mirador puede ser maravillosa —dijo—. Pero ayer mandaron a mi aprendiz a trabajar dos veces.

Teren miró las ventanas. Alis señaló su cuaderno.

—Podemos mantener la luz y acordar una señal distinta. También podemos pedir a los custodios que revisen el mirador. No sabemos qué pasaría si intentáramos detenerlo.

[R] miró a los comerciantes, a los aprendices y a los viajeros que esperaban junto a sus carros. Ninguno parecía querer exactamente lo mismo.

### A09.S04.A · Acuerdo de horario independiente
Si comerciantes y vigilante consienten, establecer señal de apertura basada en campana/bandera pública y hora acordada localmente; no alterar reloj real del dispositivo. S05A.
### A09.S04.B · Inspección y protección del mirador
Si autoridad local y custodios aceptan, restringir acceso a soporte móvil y registrar inspección pendiente; no intervenir vestigio sin autorización. Mantener horario provisional solo si aceptado. S05B.
### A09.S04.C · Registrar desacuerdo y conservar evidencia
Sin consenso o por elección prudente. No forzar a NPC ni hacer desaparecer luz. S05C.

## A09.S05A · El pan y la bandera
A la mañana siguiente, una bandera azul anunció la apertura del mercado. La claridad dorada recorrió las fachadas como de costumbre y nadie corrió hacia los puestos.

Hessa dejó una bandeja de pan en la ventana.

—Ahora tenemos un sol para admirar y otro para levantarnos —dijo Alis.

—No —respondió la panadera—. Tenemos dos soles y, por fin, una hora.

Resultado a09_market_schedule_pact; mercado usa señal convenida, luz intacta; memoria «la bandera azul». Escena de mañana es continuación visible, no simulación por tiempo real.

## A09.S05B · El mirador custodiado
Los custodios trazaron un límite alrededor de la lámina y colocaron una señal. Alis dejó copias de sus dibujos en la caseta de Teren.

—Podríamos tardar mucho en entenderlo —dijo él.

Alis levantó la vista hacia la luz que cruzaba las ventanas.

—No hay prisa. Primero, que nadie salga herido.

Hessa llevó pan para los custodios. Dejó uno aparte, envuelto en papel.

—Ese es para el segundo sol. A ver si con eso se queda tranquilo.

Resultado a09_mirador_review_pending; soporte restringido, estudio pendiente, memoria «los dibujos de Alis». No resolver causa ni funcionamiento. No declarar horario acordado sin consentimiento.

## A09.S05C · Las ventanas doradas
Alis guardó los papeles y Hessa se llevó el reloj de arena.

—Volveremos a discutir mañana —dijo Teren.

—Eso no es una predicción —respondió Hessa—. Es una costumbre.

La claridad volvió a tocar los tejados. Durante un instante, incluso quienes discutían se quedaron mirando.

Resultado a09_schedule_dispute_pending; preservar evidencia, conflicto abierto, memoria «las ventanas doradas». No castigo ni colapso de mercado.

## A09.END · Una última ventana
Al salir de la plaza, [R] vio a un pequeño Raider que sostenía un trozo de vidrio amarillo frente al cielo. Su acompañante le había dado otro azul.
Los dos miraban la luz por turnos. En aquel momento no parecía importarles demasiado cuál de los amaneceres era el verdadero.
[R] siguió su camino mientras el color dorado se desvanecía de las piedras.

## A09.R01 · La libreta del mirador
Si pacto: Hessa señala bandera y cuenta que ahora puede planificar su turno; no afirmar prosperidad general sin evidencia.
—Te guardé un pan. Lo hice a la hora correcta, que es la hora en que está caliente.
Si revisión pendiente: Teren señala las marcas del límite. Alis ofrece contrastar nuevas observaciones, sin habilitar acceso restringido.
—Todavía tenemos más dibujos que respuestas. Es un progreso modesto, pero es nuestro.
Si desacuerdo o aplazamiento: Hessa ofrece asiento y Alis presenta el cuaderno. Retomar S02 o S04 según evidencia; no duplicar hechos. Guardar a09_city_return_seen.

## Grafo y producción
| Origen | Opción | Destino | Estado |
|---|---|---|---|
| S01 | A/B/O | S02 | pista real |
| S02 | mirador / plaza | S03.M / S03.P | observación |
| S02 | aplazar | libre/R01 | pendiente |
| S03 | contraste / testimonio | S04 | evidencia parcial o combinada |
| S04 | horario acordado | S05A | pacto |
| S04 | inspección aceptada | S05B | restricción |
| S04 | desacuerdo | S05C | pendiente |
| S05A/B/C | cierre | END | memoria |
| END | retorno | R01 | estado vigente |

Ecos: si song_tower o song_valley, una frase opcional sobre cómo las luces recuerdan patrones de la Encrucijada, sin afirmar una red causal. Sin ese hecho, no evocar canción. Autor: la lámina puede ser vestigio antiguo, su función y cambios quedan abiertos. No establecer origen tecnológico visible. Producción: misma plaza en dos estados de luz, sombras pre-renderizadas y brillo reutilizable; no requerir iluminación dinámica ni simular hora real. Escenarios y NPC candidatos. QA: observación sin audio, sin don, sin compañeros, evidencia insuficiente, acceso bloqueado, consentimiento negado, horarios ficticios independientes del reloj de hardware. Coordinar locales y rutas con RB02.
