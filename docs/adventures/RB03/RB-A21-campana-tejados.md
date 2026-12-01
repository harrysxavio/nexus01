# RB-A21 · La campana sobre los tejados
Revisión 001 · Volumen IV: Donde la oscuridad tiene dientes · Guion de papel, canon candidato.
Fuentes: ESTANDAR_NARRATIVO v005 y suplemento de acción, CONTINUIDAD_NARRATIVA, ENCOUNTERS_V012, DUAL_AGENCY_V012, GUIDE_CODEX_V012, CIRCLE, WORLD_ATLAS_RB_MAP_V001, A09, A14/A16.
## Ficha
Bastión de Valdren, Plaza del Primer Sol, Pasaje de los Postigos y Mirador de las Grullas reutilizados de A09; todos candidatos, sin aristas regionales aprobadas. Solo habilitar al validar acceso entre escenarios y retorno. No usar el reflector A09 como arma ni declarar resuelto su problema. NPC: Hessa (panadera), Teren (vigilante) de A09, si presentes; Sarel (mensajera local candidata, conoce señales de tránsito), Brum no se usa como nombre para evitar confusión con Bruma. Grupo atacante: saqueadores oportunistas candidatos que persiguen suministros de la plaza; tres siluetas visibles máximo, no facción universal ni Orden del Umbral. Jefe de oleada: adversario con escudo y arma compatible de catálogo, conocido como el Capitán del Cordón Rojo por pañuelo visible (apodo de evento, no nombre global); no identificarlo con Veyran ni con capitanes P06/A15. Tipo: combate urbano, defensa, contragolpe, evacuación y rescate. Cinco pulsos máximo, sin temporizador. Objetivos: proteger vecinos, mantener corredor, vencer la incursión si acción válida. Sin arma/don/IA/red/segundo Raider necesarios para evacuación. Victoria requiere motor, no solo escribir golpe. [R] nombre de instancia, concordancia dinámica.
Mapa escénico candidato, no ejecutable: P plaza, T puesto seguro en borde plaza, J acceso de pasaje, V patio interior protegido, M mirador (solo observación antes/retorno si autorizado, no necesario). Enlaces P-T, P-J, J-V, P-M sujetos a RB02, ruta de evacuación P-T o J-V comprobada antes de iniciar. No obligar saltos de tejados, escalada peligrosa ni nuevo nodo. Campana manual de alerta local candidata, distinta de señal A09 de apertura; señal de peligro por texto+icono, no depender audio. Si A09 alteración activa, conservar estado; conflicto A21 no explica luz. Los guiones no fijan geometría ni combate en tiempo real.

## A21.S01 · Los panes de la víspera
**Manuscrito**
En la Plaza del Primer Sol, Hessa había dejado tres panes junto a la ventana, lejos de las manos de quienes todavía no habían pagado. El aire olía a masa cocida y a las piedras que comenzaban a calentarse.

—Uno es para Teren —dijo—. Si alguien consigue que baje del mirador antes de que se enfríe, le daré otro.

Sarel apareció por el pasaje. No llevaba la bolsa de correspondencia sobre el hombro, como acostumbraba. La sostenía contra el pecho.

—Han detenido un carro fuera de la plaza.

Hessa dejó de envolver el pan.

—¿Quiénes?

—No los conozco. Vienen hacia aquí.

Desde el acceso llegó un grito. Un puesto de madera se inclinó y varias cestas rodaron sobre el pavimento.

Teren, si presente, pidió despejar la entrada.

**Control:** Hessa/Sarel presentes; Teren opcional o encargado local aprobado. Si no hay ambos NPC principales, aplazar. No confirmar filiación ni número fuera de grupos visibles. Entrada segura, acceso a plaza y retorno validados, aviso de conflicto ficticio. No resolver A09 ni otras emergencias automáticamente.
A. Consultar a Sarel por salida segura. «Sarel señaló el pasaje. —Ese tramo lo he recorrido hace un momento. Hay que comprobar que siga libre». a21_exit_hint. 
B. Examinar cobertura y puesto de alerta con Teren/encargado presente. «[R] distinguió la zona firme desde la que podían avisar a los vecinos». a21_alert_position_seen si real.
O resolver elegible. Si no acepta encuentro, S09D antes de combate.

## A21.S02 · El cordón rojo
**Manuscrito**
Los primeros saqueadores entraron por la plaza empujando los puestos. Uno arrastraba un saco de provisiones. Otro se detuvo frente al pasaje y levantó el arma.

Detrás apareció una figura con un escudo marcado por una franja de tela roja. Miró los carros, los almacenes y las personas que intentaban apartarse.

—Las provisiones —dijo—. Dejadlas y podremos marcharnos.

Hessa se colocó junto a la ventana de su tienda.

—¡Apartaos de la plaza!

[R] vio a Sarel hacer señales a los viajeros para que retrocedieran.

**Control:** anuncio de ataque y condiciones visibles. La amenaza es sobre bienes y personas presentes, no masa sin recuento. No inventar heridas. Guardar a21_raiders_seen, a21_redcord_seen si observado. Si grupo no disponible por estado, S09D. No atribuir símbolo a Orden. S03.

## A21.S03 · La primera línea (pulso 1)
**Amenaza:** primera oleada avanza hacia carros/vecinos, líder permanece en acceso según fase; mostrar tramo seguro.
**Manuscrito de anuncio**
El saqueador más próximo levantó el arma. Sarel se quedó junto al primer carro. [R] vio a los vecinos buscar por dónde apartarse.

A. Sugerir cubrir retirada y despejar espacio, acción ordinaria válida. Éxito: «[R] se interpuso en la posición firme. Sarel hizo pasar a quienes podían alcanzar el corredor». a21_cover_ready; recuento real independiente. Fallo: «El acceso quedó bajo amenaza. Sarel llamó a los vecinos desde el tramo firme».
B. Sugerir dispersar la primera oleada con acción ofensiva/defensiva compatible. Éxito: «El primer saqueador retrocedió; los demás perdieron el espacio que habían ganado junto al carro». a21_wave1_repulsed. Fallo: «El grupo mantuvo su posición. [R] tuvo que apartarse». 
O resuelve viable. BARRIER opción de intervención solo si aplica, coste autorizado y efecto confirmado. S04 o S09D/checkpoint.

## A21.S04 · La campana de la plaza (pulso 2)
**Amenaza:** segundo grupo intenta ocupar el pasaje; aviso local puede ayudar a ordenar personas si posición segura. No atraer refuerzos invisibles.
**Manuscrito**
El sonido de la madera al romperse se mezcló con los avisos de los vecinos. Sarel señaló la campana manual, si ancla aprobada, o el puesto de alerta autorizado.
—¡Necesitamos que sepan por dónde salir!
[R] distinguió al grupo que intentaba cerrar el paso.

A. Sugerir alcanzar puesto de alerta y coordinar salida. Éxito: «La señal de peligro recorrió la plaza. Sarel indicó el corredor a quienes podían verlo». a21_alert_raised solo alerta confirmada; no evacuar por sonido. Si sin campana, variante «[R] levantó la señal de peligro junto al puesto». Fallo: «El grupo cerró el acceso al puesto. [R] volvió a la cobertura».
B. Sugerir contragolpe contra grupo que amenaza J si viable. Éxito: «La oleada cedió terreno. El acceso al pasaje quedó libre durante un instante». a21_passage_window. Fallo: «Los saqueadores mantuvieron el acceso».
O resolver válida. DISTRACT/ANCHOR solo objetivo marcado y efecto permitido; no ordenar voluntad de enemigos. S05 si viable, S09D si no.

## A21.S05 · Los últimos carros (pulso 3)
**Amenaza:** líder se aproxima a la salida; objetivos de evacuación y defensa independientes. Mostrar recuento cualitativo/real, nunca «todos» sin comprobación.
**Manuscrito**
Hessa había dejado los panes en el mostrador. Si estaba presente y tenía paso seguro, ayudó a indicar el corredor a los vecinos que aún no habían salido. Sarel revisó los nombres disponibles.
—¡Todavía falta comprobar este lado!, si recuento incompleto.
El hombre del cordón rojo levantó el escudo. Los saqueadores se reunieron detrás de él, si aún activos.
A. Sugerir escoltar a los vecinos por P-T o J-V, según ruta comprobada. Éxito: «[R] acompañó al grupo hasta el recinto seguro. Sarel volvió a contar los nombres». a21_people_moved (cantidad confirmada), a21_evacuation_complete solo todos los presentes inicialmente en objetivo, localizados y seguros. Fallo: «No todos pudieron alcanzar el corredor. Sarel conservó los nombres pendientes». 
B. Sugerir mantener la línea contra el líder, si posición y capacidad. Éxito: «El hombre del cordón rojo tuvo que retroceder. Su escudo quedó fuera de posición durante un instante». a21_captain_opening si real. Fallo: «El escudo resistió. [R] perdió la oportunidad».
C. Retirada ordenada si disponible; S09D después de desplazamiento confirmado.
O resuelve válida. Apoyo [C] opcional confirmado, una ayuda externa candidata, no exigir sincronía; ayuda tardía no aplica ni cuesta. S06.

## A21.S06 · El hombre del escudo (pulso 4)
**Amenaza:** escudo elevado y acción anunciada; atacante intenta recuperar la plaza, no atacar gente ya evacuada. Si líder se retiró/derrotó antes, no reactivar; ir S08 según estado.
**Manuscrito**
El hombre del cordón rojo miró a los suyos.
—¡Conservad el carro!
Después dirigió su atención a [R]. El escudo descendió lo suficiente para dejar visible el movimiento de su arma.
[R] sintió cómo se reducía el espacio entre ambos.

A. Sugerir esquivar y contraatacar si técnica ordinaria o arma compatible. Éxito: «[R] salió de la trayectoria y respondió. El escudo golpeó el suelo antes de que el saqueador recuperara la posición». a21_captain_staggered, no desarme automático. Fallo: «El hombre conservó el escudo y volvió a avanzar».
B. Sugerir proteger el corredor y ceder espacio hacia cobertura, si válida. Éxito: «[R] se mantuvo entre el líder y el paso. Los viajeros que aún podían moverse ganaron distancia». a21_corridor_held solo confirmado. Fallo: «El líder cerró el espacio. [R] buscó otra posición firme».
O resolver elegible. HEAL/BARRIER solo catálogo confirmado. Si ya no hay amenaza y grupo seguro, S08A/B. Si derrota, S09D/S10.

## A21.S07 · El contragolpe (pulso 5)
**Amenaza:** líder intenta último avance o retirada según plan y estado real; mostrar objetivo alcanzable (derrotar, repeler, asegurar evacuación) antes de sugerencia.
**Manuscrito**
El pañuelo rojo se movió sobre el borde del escudo. El líder miró el acceso, después a sus compañeros. Si la oleada había cedido, quedaba menos espacio para sostener la incursión.
A. Sugerir acción decisiva si ventana de vulnerabilidad y capacidad real. Éxito confirmado: «El hombre del cordón rojo perdió el equilibrio. Su escudo cayó. [R] se apartó cuando el adversario dejó de combatir». a21_captain_defeated; S08A si oleada neutralizada. Si otros activos, no victoria global; S08B si se retiran realmente o S09C/D según salida. Fallo: «El adversario recuperó el escudo. [R] interrumpió el avance». S09C/D o S10.
B. Sugerir repeler la incursión sin derrota del líder, si salida atacante disponible y presión defensiva válida. Éxito: «El hombre del cordón rojo hizo una seña. Los saqueadores abandonaron el acceso». S08B solo retirada confirmada. Fallo: «La orden no produjo una retirada. El acceso siguió en disputa». S09C/D.
C. Completar evacuación por corredor abierto. «[R] acompañó a los vecinos hasta la posición segura». S09C al confirmar objetivo; si parcial, S09D/S10. No obligar combate.
O resolver válida. Si agotamiento/ninguna viable, S10. Sin sexto pulso obligatorio. No inventar captura, muerte ni botín. Si el objetivo de evacuación está confirmado pero el líder continúa activo, S09C; si no, S09D/S10.

## A21.S08A · El escudo en el suelo
**Manuscrito**
El ruido de los carros se había detenido. El escudo del cordón rojo descansaba sobre el pavimento, si caída confirmada. Sarel miró la plaza.
—¿Ha terminado?
[R] comprobó el estado de los adversarios antes de responder.
Si grupo neutralizado: —Aquí, sí.
Teren, si presente, se ocupó de cualquier custodia autorizada. Si no, el responsable local comprobó el perímetro.
**Control:** a21_raid_defeated solo líder y oleada neutralizados, no captura automática. Personas, bienes y heridos según estados; líder vivo/retirado/inactivo según motor, no muerte permanente ni ejecución. END.

## A21.S08B · La plaza que resistió
**Manuscrito**
Los últimos saqueadores abandonaron el acceso. Hessa miró los puestos desde el lugar seguro.
—Mañana habrá mucho que recoger.
Sarel volvió a comprobar el corredor.
—Hoy todavía tenemos gente que buscar, si recuento pendiente. Si completo: —Hoy ya sabemos quién está aquí.
**Control:** a21_raid_repulsed solo retirada confirmada, amenaza fuera de plaza, no afirmar derrota del líder. Si no hay Hessa, omitir diálogo. END.

## A21.S09C · La campana tras la puerta
**Manuscrito**
Desde el refugio alcanzado, los vecinos volvieron a oírse unos a otros. Sarel leyó la lista de personas que habían llegado.
Si todos en objetivo local están seguros: —Están aquí.
Si hay alguien fuera del objetivo inicial o sin localizar, no afirmar total mundial.
[R] miró hacia la plaza. Todavía no podía asegurar que hubiera quedado libre de saqueadores.
**Control:** a21_evacuation_secured si objetivo de evacuación definido y comprobado, no victoria sobre incursión. Bienes/amenaza independientes. END.

## A21.S09D · Una plaza para recuperar
**Manuscrito**
En el refugio realmente alcanzado, Sarel colocó las anotaciones donde el responsable pudiera consultarlas. [R] describió únicamente los lugares que había podido comprobar.
Si aplazó: «La alarma seguía siendo una razón para esperar instrucciones, no una victoria que ya pudieran contar».
Si retirada/derrota: «Los vecinos seguían necesitando ayuda. [R] tendría que recuperar fuerzas antes de intentarlo otra vez».
**Control:** a21_retreat_or_defer, motivo y estado real; no matar NPC fuera de pantalla ni curación gratuita. Si no llegó a refugio, S10.

## A21.S10 · La cobertura
**Manuscrito:** «[R] permaneció en el último tramo firme. Todavía quedaba una salida por comprobar».
**Control:** checkpoint seguro, posición real, recuperación autorada por reglas antes de habilitar. No fingir llegada ni reiniciar batalla. Retorno a S09C/D solo después de resultado confirmado.

## A21.END · El pan de Hessa
**Manuscrito**
En el lugar seguro, Hessa examinó los panes que realmente conservaba. Si provisiones disponibles y ofrece uno: —Este no estaba destinado a una hazaña. Pero puedes comerlo.
Si no hay pan: —Cuando vuelva a encender el horno, te lo haré saber.
Sarel conservó el recuento de viajeros. Si hubo señal observada, recordó que las alertas locales servían para que otros supieran cuándo un camino necesitaba atención.
[R] escuchó el rumor de la plaza desde el lugar que realmente había alcanzado.
**Control:** a21_seen; a21_public_signal_account solo si alerta o referencia observada y testimonio autorizado. No gastar/entregar provisiones por texto. Pista opcional de costumbres de tránsito independiente de victoria y no prueba de Trama. Hessa/Sarel solo si presentes; fallback «[R] conservó el recuerdo de la plaza y las preguntas pendientes». R01: «Sarel revisó el recuento. —¿Qué hemos podido comprobar desde entonces?». Solo novedades escritas y confirmadas; si amenaza pendiente, nueva escena autorizada, no respawn ni recompensa repetida.

## Transiciones y consecuencias
| Origen | Condición | Destino | Estado |
|---|---|---|---|
| S01 | aceptar y acceso | S02 | preparación |
| S01 | aplazar | S09D | sin combate |
| S02 | amenaza habilitada | S03 | encuentro |
| S03–S06 | pulso válido | siguiente | hechos y recuento |
| S03–S06 | amenaza neutralizada o retirada confirmada | S08A/B | objetivo real |
| S03–S06 | retirada/derrota | S09D/S10 | estado real |
| S07 | derrota completa/repeler | S08A/B | resultado |
| S07 | evacuación completa | S09C | personas seguras |
| S07 | fallo/retirada parcial | S09D/S10 | pendiente |
| S10 | recuperación válida | S09C/D | posición |
| S08/S09 | zona segura | END | cierre |
| END | regreso | R01 | estado |
Regla transversal de presentación: cada NPC y enemigo habla/actúa solo si está presente y su posición permite esa acción; si Sarel/Hessa no están, narrar el recuento o bienes realmente observados sin diálogo. Si se acaba la amenaza antes de cinco pulsos, cerrar por estado confirmado; si quedan vecinos pendientes, permitir desplazamiento ordinario validado, con éxito «Los viajeros alcanzaron el recinto seguro» y recuento, o fallo «El corredor no era transitable», pendiente. Cuatro familias de desenlace, independientes del recuento de bienes y personas. Persistir posición, grupo, líder, amenaza, alertas, recuento, permisos, recursos, memoria y estado del encuentro por evento único. Motor resuelve primero, animación después. No confundir retirada del líder con derrota ni declarar victoria global con enemigos activos. No penalizar ausencia, no exigir don/arma/red para protección y escape. Modo clásico completo.
## Cues, QA y secretos
RB02: plaza/pasaje/mirador reutilizados A09 pero rutas y anclas de combate/escape candidatas; mantener geometría día/noche; no producir tejados transitables por título. RB01: Hessa/Teren si aprobados, Sarel, líder y 1–3 siluetas de grupo; poses guardia, ataque, retroceso, desarme solo confirmado, caída de escudo opcional; reutilizar bases. RB04: impactos, polvo, señal alerta, protección, animaciones de 1–3 s candidatas; no poderes nuevos. UI amenaza/objetivo, estado Raider y dos opciones grandes por página; resto paginado, no reloj real. Narrador épico en entrada, frases concisas en pulso, diálogos urgentes y consecuencia concreta. QA documental: sin A09, con A09 pendiente, ausencia Teren, alerta sin campana, sin arma/don, defensa, repeler, evacuar, derrota, recuento incompleto, red caída, ayuda tardía, checkpoint y retorno. No pruebas en placa ni motor; mapa regional pendiente. Secretos: no fijar origen del grupo, filiación, motivo más allá del objetivo visible ni relación con Desvanecimiento. Segunda pasada editorial incorporada, revisión humana pendiente.
