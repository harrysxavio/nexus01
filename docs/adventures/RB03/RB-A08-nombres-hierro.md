# RB-A08 · Los nombres del hierro
Revisión 001 · Guion de papel. Volumen II: Allí donde termina el mapa.

## Ficha
Región: Tierras de Drakhar. Localidades candidatas: Forja de las Tres Brasas, Sala de los Yunques, Galería del Hierro Dormido. Tipo: investigación histórica, conflicto familiar, jefe por fases y desenlace social. Entrada: destino descubierto y recorrido válido. NPC: Meran, maestro artesano que ha dedicado su vida a la reputación familiar; Dalia, su hija y aprendiz de grabado; Varek, encargado de seguridad de la galería. [R] es nombre de instancia. No exigir don, arma, IA ni conexión. El centinela es un peligro de entorno, no origen confirmado de toda la magia. Evitar revelar secretos de los arquetipos de origen.

## A08.S01 · El apellido en la hoja
El primer martillazo sonó cuando aún era de noche.

Al segundo, una ventana se iluminó. Al tercero, [R] comprendió que en la ciudad de las forjas nadie necesitaba gallos.

Meran estaba examinando una espada sin filo. Su hija Dalia sostenía un pincel tan fino que parecía hecho con un solo cabello.

—¿Para quién es? —preguntó [R].

—Para nadie —respondió Meran—. Es la hoja de mi padre. Nunca la terminó.

Dalia levantó la vista.

—Tampoco la empezó.

El martillo quedó inmóvil sobre el banco.

La muchacha acercó un papel a la luz. Había copiado una inscripción del reverso de la hoja, bajo una capa de barniz reciente. Dos nombres ocupaban el espacio donde Meran recordaba uno solo.

—No es una firma —dijo él.

—Entonces iremos a buscar otra igual.

Meran miró el papel. Había pasado toda su vida diciendo que la primera hoja de la familia había salido de aquel taller. Por primera vez parecía desear que nadie le hubiera preguntado nunca por ella.

### A08.S01.A · Escuchar al maestro
—¿Qué recuerda de su padre?
Meran acarició una muesca del yunque.
—Que trabajaba con la puerta abierta. Decía que una buena hoja empieza por saber a quién va a proteger.
Guardar a08_meran_testimony; no validar autoría.
### A08.S01.B · Examinar la copia con permiso
Dalia mostró una letra partida en dos.
—Se repite en los soportes viejos de la galería. Quiero saber si se trata de un nombre o de una marca de oficio.
Guardar a08_mark_copy; no confirmar significado.
### A08.S01.O · Observar
Meran pidió que guardaran la hoja antes de que llegaran los clientes. El Raider resuelve una de las acciones elegibles, según su intención. No asignar ambas pistas por defecto.

## A08.S02 · La sala de los yunques
Varek esperaba junto a la puerta de una galería excavada en la roca.

—Podéis mirar las inscripciones de la primera sala. La segunda está cerrada. Los soportes del techo llevan semanas haciendo ruido.

Dalia abrió su cuaderno.

—Mi abuelo venía aquí.

—Y mi abuela jamás se comía las verduras —contestó Varek—. No por eso voy a aconsejarte que sigas su ejemplo.

Dentro de la primera sala, los yunques no parecían haber sido colocados para trabajar. Formaban un semicírculo alrededor de una figura inmensa, inmóvil, cubierta de costras oscuras. En sus brazos había grabados semejantes a los de la espada.

Algo vibró bajo los pies de [R]. La figura abrió una mano.

Varek dejó de sonreír.

—Atrás.

Entrada a S03 solo si zona permitida y retirada validada; si cierre impide entrar, S02.P.
### A08.S02.P · Las puertas cerradas
Varek señaló el tablero de avisos.
—Cuando sea seguro, avisaré a Dalia. Hoy tenemos suficientes cosas que reparar sin sumar una puerta rota.
Guardar a08_gallery_pending; salida libre, R01 posterior.

## A08.S03 · El centinela sin nombre (encuentro, fase 1)
La figura se incorporó. Su cabeza casi rozaba el techo. Tenía un hombro torcido y, en lugar de ojos, una luz que recorría la sala de un extremo a otro.

Un golpe de su brazo hizo saltar chispas del suelo. Varek tiró de Dalia hacia una columna.

—¡No os quedéis en medio!

La figura volvió a levantar el brazo. No perseguía a los viajeros más allá de una línea oscura que cruzaba la piedra.

### A08.S03.A · Retirar al grupo
Requiere camino de retirada viable. No se exige arma ni don.
[R] indicó la salida. Dalia apretó el cuaderno contra el pecho mientras Varek retrocedía sin perder de vista a la figura. El golpe cayó justo donde habían estado.
Llegaron a la entrada con las manos vacías.
Guardar a08_group_out; ir S05C. No derrota automática ni objeto.
### A08.S03.B · Proteger y observar desde cobertura
Solo cobertura real, retirada disponible, NPC aceptan.
El brazo del centinela descendió de nuevo. Esta vez [R] vio que golpeaba el mismo borde de piedra. Entre un movimiento y otro, la luz se detenía junto a una marca circular.
—Está repitiendo algo —dijo Dalia.
Varek le hizo una seña para que bajara la voz.
Guardar a08_repeat_pattern; ir S04. Cues: golpe, chispas, cobertura. No declarar intención consciente.
### A08.S03.C · Interposición defensiva compatible
Solo técnica del Raider o apoyo del Guía autorizado, objetivo y coste válidos. No exigir ataque ni otorgar poder inventado. El motor resuelve protección y cobertura; éxito permite S04, si no, S03.A si retirada válida. Texto con efecto ya resuelto:
La luz se quebró un instante entre el brazo y el suelo. Varek aprovechó aquella pausa para alcanzar la columna. [R] pudo distinguir la línea que la figura no cruzaba.
Si no hubo luz por el efecto real, sustituir por «El golpe no alcanzó la columna». Guardar a08_repeat_pattern solo si observación ocurrió. No alterar daño ni salud por texto.

## A08.S04 · El centinela (fase 2)
En la pared lateral había una barra unida a la piedra por dos bisagras. Varek la señaló.

—Es el cierre de la sala. Si conseguimos bajarlo, podremos separar esto del resto de la galería.

Dalia señaló una placa caída al otro lado de la línea.

—Y ahí está la inscripción.

El centinela se volvió. La luz de su rostro pasó sobre [R] y se detuvo.

### A08.S04.A · Cerrar el paso y evacuar
Si barra accesible desde zona firme, autorización Varek y ruta segura. Alternativa ordinaria sin magia.
Varek bajó la barra. Una celosía de hierro descendió entre las columnas. El centinela golpeó el suelo una vez más; después, volvió a la posición que ocupaba cuando habían llegado.
No sabían si volvería a moverse. Pero por el momento ya no podía alcanzar el corredor.
Guardar a08_gallery_secured; ir S05A. No declarar centinela destruido ni seguridad permanente.
### A08.S04.B · Copiar desde posición protegida y evacuar
Solo si visibilidad real permite copia sin cruzar línea peligrosa, retirada válida y Dalia acepta. Puede usar ayuda compatible de observación; no necesidad de don. No tomar placa ni comprometer salida.
Dalia se arrodilló tras la columna. El pincel se le quebró entre los dedos. Sacó otro del bolsillo.
—Mi padre siempre dice que hay que llevar dos.
Cuando el centinela se volvió, cerró el cuaderno.
—Ya está. Nos vamos.
Guardar a08_second_mark_copy; ir S05B. Galería restringida, amenaza no resuelta.
### A08.S04.C · Retirada
Si ruta viable. Si falta, no forzar transición: mantener cobertura validada, consultar ayudas existentes y abrir acción de evacuación al comprobarla. No temporizador real.
[R] retrocedió hasta el corredor. El último sonido que llegó de la sala fue un golpe apagado. Varek cerró la entrada y colgó la advertencia.
Guardar a08_group_out; ir S05C.

## A08.S05A · El hierro que protege
Meran escuchó el relato sin interrumpir. Al saber que la galería estaba separada del corredor, dejó el martillo.

—Entonces no sabemos quién hizo la hoja.

—Todavía no —dijo Dalia.

El maestro volvió a mirar el papel.

—Bueno. Al menos tú has vuelto.

Colgó la hoja sin filo en la pared, donde pudiera verla quien entrara al taller. Junto a ella puso la copia inicial, sin atribuir autoría.

Resultado: a08_archive_open_question, a08_gallery_secured; memoria «todavía no». No confirmar nombres por falta de copia adicional. R01 permite investigación posterior.

## A08.S05B · El nombre al lado del nombre
La segunda copia mostraba los mismos dos signos, pero separados por una figura pequeña que Dalia interpretaba como una herramienta.

—Quizá eran dos artesanos —dijo.

Meran examinó el cuaderno durante tanto tiempo que [R] llegó a pensar que no hablaría.

—Mi padre nunca dijo que trabajara solo.

—Tú sí.

—Ya lo sé.

El maestro se sentó. Deslizó la copia hacia su hija.

—Escribe eso primero. Lo que sabemos. Después, lo que no sabemos.

Resultado a08_shared_attribution_inquiry; conservar dos copias con consentimiento de Dalia; no establecer autoría definitiva. Galería restringida. Memoria «lo que no sabemos». R01.

## A08.S05C · La hoja sin respuesta
Meran puso agua a calentar. No preguntó por las inscripciones hasta que Dalia hubo dejado de temblar.

—Volveremos cuando Varek diga que se puede —dijo ella.

Meran asintió y se acercó al banco.

—Mientras tanto, tengo una hoja que terminar.

Le tendió el paño con el que envolvía la espada.

—¿Me ayudas a guardarla?

Resultado a08_inquiry_pending, galería cerrada; memoria «la hoja sin respuesta». No penalización ni pérdida de pista.

## A08.END · La marca nueva
A la salida, [R] vio que los aprendices habían empezado su turno. Cada cual llevaba una pieza de metal con una marca distinta. En un banco, dos trabajaban sobre la misma hoja, turnándose el martillo sin necesidad de hablar.
El sonido de las forjas acompañó al Raider hasta la calle.

## A08.R01 · El taller abierto
Si galería asegurada: Varek explica que solo una inspección futura puede declarar seguro el lugar; si no se ha hecho, no abrir S02. Si investigación pendiente, Dalia ofrece volver cuando haya acceso. Si copias reunidas:
—Han venido tres artesanos a mirar los signos —dijo Dalia—. Tenemos cuatro interpretaciones. El cuarto es mi padre, que se niega a contar como artesano cuando discute conmigo.
Permitir comparar copias con evidencia autorizada; nueva investigación, no resolver automáticamente. Guardar a08_workshop_return_seen una vez.

## Transiciones
| Origen | Opción | Destino | Efecto |
|---|---|---|---|
| S01 | A/B/O | S02 | testimonio/pista |
| S02 | entrada validada | S03 | encuentro |
| S02 | galería cerrada | S02.P | pendiente |
| S03 | retirada | S05C | grupo fuera |
| S03 | cobertura/protección válida | S04 | patrón observado |
| S04 | cierre | S05A | galería separada |
| S04 | copia y salida | S05B | evidencia |
| S04 | retirada | S05C | seguridad |
| S05A/B/C | cierre | END | memoria |
| END/S02.P | regreso | R01 | libre o nueva inspección visible |

Producción: dos fases, peligro anticipado, cámara de escena estable, animación de centinela (reposo, alzada, golpe, retorno), destello reutilizable, puerta/celosía. Efectos del Guía y técnicas se vinculan al catálogo RB04 por compatibilidad real, no por color. No crear hitpoints ni poderes nuevos. QA: no arma, no don, no otro jugador, técnica incompatible, interrupción, inventario lleno (copias narrativas no objetos hasta validar), ruta cerrada, no duplicar recompensas. Autor: la atribución de la hoja es un asunto Raider; no resolverla con conocimiento de máquinas. El centinela puede ser vestigio activo, no confirmar origen. Coordinar locales con RB02 y animaciones con RB01/RB04.
