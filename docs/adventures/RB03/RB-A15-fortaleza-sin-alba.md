# RB-A15 · La fortaleza sin alba
Revisión 001 · Guion de papel. Volumen III: El juramento de los que regresan. Fuentes: ESTANDAR_NARRATIVO v002, NARRATIVE_V010, WORLD_ATLAS_RB_MAP_V001, ENCOUNTERS_V012, DUAL_AGENCY_V012, CIRCLE. Canon candidato.
Región: Tierras de Drakhar. Localidades candidatas: Fortaleza de los Siete Arcos, Patio de las Cadenas, Sala del Alba; rutas aún no aprobadas. Tipo: expedición, jefe por cuatro pulsos, victoria/derrota/escape. Entrada: destino descubierto y acceso validado. No exige A08 ni A14; eco opcional. NPC: Irae, capitana que protege refugiados y teme perder el paso; Toren, herrero veterano que conoce cierres de la fortaleza. Jefe: el Centinela de las Cenizas (desarrolla el ejemplo de ENCOUNTERS_V012 sin convertir parámetros candidatos en regla), guardián activo con placas oscuras y grietas luminosas. No es el centinela A08; no atribuir conciencia ni origen confirmado. [R] nombre de instancia.
 
## A15.S01 · La última puerta
La fortaleza no tenía una bandera en lo alto. Tenía una manta, atada a una lanza, para que los viajeros supieran dónde encontrar refugio.
Irae recibió a [R] junto a la puerta.
—Tenemos doce camas y diecisiete huéspedes —dijo—. Si trae una decimoctava persona, le agradeceré que traiga también una cama.
Toren dejó un cubo de agua junto al muro.
—La sala del Alba ha vuelto a encenderse.
La capitana cerró los ojos un instante.
—Entonces tenemos otro problema.
Desde el interior llegó un golpe, profundo como el sonido de un yunque bajo el agua.
Toren señaló un arco cubierto de hollín.
—La última vez, aquello estuvo quieto mientras cerrábamos el paso. Ahora la puerta no termina de bajar.
 
### A15.S01.A · Preguntar por los refugiados
Irae mostró la ruta hacia el patio exterior. —Pueden salir por aquí si mantenemos despejado el arco.
Guardar a15_evac_route_hint, no certificar hasta validación.
### A15.S01.B · Escuchar a Toren
El herrero dibujó una placa y una grieta. —Hay una junta que cede cuando levanta el brazo. No sé qué hay dentro. Solo sé dónde deja de estar cubierto.
Guardar a15_joint_hint, vulnerabilidad candidata a comprobar.
### A15.S01.O · Observar
[R] miró las mantas extendidas junto a la puerta y la luz que nacía detrás del arco. Resolver A/B por intención. S02.
 
## A15.S02 · El patio que respiraba
La puerta se alzó un palmo. Una luz roja atravesó el patio, y de la sombra salió una figura de metal negro, tan alta como el arco. A cada paso caían fragmentos de ceniza de sus hombros.
Toren retrocedió.
—No es una de nuestras estatuas.
El centinela levantó el brazo. En la piedra apareció un círculo de brasas.
Irae gritó:
—¡Fuera del círculo!
Amenaza telegráfica, refugio y retirada previamente comprobados. Objetivo general: contener la amenaza o evacuar, sin obligar a derrotar. Cuatro pulsos máximo de ruta de jefe; no cronómetro. Si no se acepta entrar, S07C con retirada antes de combate, sin declarar derrota.
 
## A15.S03 · El primer golpe (pulso 1)
- A sugerir esquivar y conducir al grupo hacia cobertura firme. Éxito: «[R] salió del círculo cuando Irae levantó el escudo. El brazo cayó y la piedra se cubrió de grietas. Los viajeros alcanzaron la columna». Guardar a15_cover_established si cobertura real. Fallo: «El golpe alcanzó el borde del paso. Irae señaló otra posición». Motor determina daño; ir retirada segura si agotamiento.
- B sugerir ataque/defensa contra junta expuesta únicamente si objetivo, técnica y arma o acción corporal válida. Éxito: «La placa del hombro se desplazó. Por primera vez la luz del centinela perdió su ritmo». Guardar a15_joint_exposed si resultado autorizado. Fallo: «La placa resistió. El centinela volvió a levantar el brazo». No añadir daño por prosa.
- C observar; Raider ejecuta una opción válida según intención, no tercera victoria vacía.
Apoyo de Guía (p.ej. barrera) solo por catálogo, coste y objetivo. Si mitigación confirmada: «El impacto perdió fuerza antes de alcanzar la posición de [R]». No afirmar luz si efecto no luminoso. Si no confirmado, narrar resultado ordinario. S04 o S07C si retirada.
 
## A15.S04 · Los hijos de las brasas (pulso 2)
El centinela abrió ambas manos. Entre las columnas se encendieron tres siluetas de brasas. Una se precipitó hacia la puerta de los refugiados.
—¡No dejéis que alcancen el patio exterior! —gritó Irae.
Oleada lógica, una a tres siluetas, objetivo despejar corredor.
- A cubrir ruta y evacuar refugiados presentes. Éxito: «Irae condujo al último grupo hacia la manta de la entrada. [R] mantuvo el paso hasta que la puerta quedó libre». Guardar a15_refugees_out solo si recuento verificado. Fallo: «Todavía quedaban viajeros detrás de la columna. Irae volvió a llamar». Mantener objetivo pendiente; no forzar llegada.
- B dispersar oleada con técnica/arma/apoyo compatible. Éxito: «La primera silueta retrocedió; las otras se apartaron del arco. Por un instante el patio quedó despejado». Guardar a15_wave_cleared solo si motor confirma. Fallo: «Las brasas volvieron a reunirse. Toren señaló el corredor lateral». Retirada/cobertura válida.
- C retirada ordenada si viable: S07C. Texto «Irae hizo sonar su silbato. Nadie debía permanecer en el círculo cuando volviera a encenderse».
Si otro Guía ofrece apoyo y se confirma antes de resolver, insertar únicamente efecto validado; si tarda o no hay conexión, continuar con acción local sin fingir ayuda. S05 si viable.
 
## A15.S05 · El juramento en la piedra (pulso 3)
Toren señaló el pedestal. Bajo el hollín había palabras en una lengua que [R] podía reconocer solo si posee conocimiento autorizado; de lo contrario, Toren interpreta una parte.
—Mantener el paso —leyó—. No dice de qué lado.
El centinela se volvió hacia la puerta. Su brazo golpeó el borde del arco.
- A sugerir alcanzar posición desde la que Toren pueda activar cierre ordinario existente. Requiere ruta, posición y autorización; no exigir magia. Éxito: «Toren alcanzó la barra. —¡Ahora puedo cerrarlo!». Guardar a15_closure_ready. Fallo: «La barra quedó fuera de alcance. Toren se apartó antes de que volviera a caer el brazo». No conceder preparación.
- B sugerir concentrar acción propia sobre junta realmente expuesta; requiere a15_joint_exposed o exposición comprobada en este pulso, técnica/arma autorizada. Éxito: «La figura se inclinó. La grieta de su hombro se abrió y la luz vaciló». Guardar a15_core_vulnerable solo si objetivo compatible, no afirmar muerte. Fallo: «El golpe no cambió la marcha de la figura». Usar retirada o cierre si disponible.
- C priorizar salida del grupo: «[R] señaló el patio exterior. Toren dejó la barra. —No es la única puerta que tenemos». Si retirada válida S07C.
S06 si al menos una resolución final válida; si ninguna, retirada/cobertura sin estado terminal falso.

## A15.S06 · La sala del Alba (pulso 4)
La luz de la figura llenó el patio. Irae sostenía su escudo junto al arco y Toren miraba la barra. La última amenaza se anuncia antes de elegir: impacto hacia la zona del cierre o avance hacia el corredor, según posición real.
- A cerrar el paso con a15_closure_ready, personas fuera del alcance y confirmación del cierre. Éxito: «La puerta descendió. El centinela golpeó el metal una vez, luego otra. Finalmente se oyó solo el viento». S07A. Fallo: «La puerta se detuvo a media altura. Toren soltó la barra». S07C si salida válida; nunca declarar contención.
- B derrotar al centinela con a15_core_vulnerable, objetivo de jefe y ataque final permitido por motor. Éxito: «El último movimiento del centinela fue lento. Su brazo descendió sin fuerza; las placas se plegaron y la luz se apagó. [R] oyó el eco del golpe viajar por los arcos». S07B. No imponer técnica/arma específica ni confirmar destrucción permanente. Fallo: «La luz no se apagó. Irae llamó a [R] hacia la puerta». S07C.
- C retirada/derrota; sin necesidad de arma ni don. S07C tras salida/rescate validado. Si no posible, checkpoint seguro, consulta de opciones de rescate autorizadas, no teletransportar. La ruta de mapa debe garantizar salida antes de habilitar.
 
## A15.S07A · La puerta que sostuvo
Toren apoyó la frente contra la barra. Irae contó a los refugiados que habían llegado al patio.
—No hemos derribado al gigante —dijo el herrero.
—No era lo que necesitábamos —respondió ella.
Resultado a15_boss_contained, cierre temporal, acceso sala restringido, memoria «la puerta que sostuvo». Personas según recuento real; no declarar rescate completo automáticamente. END.
## A15.S07B · El primer silencio
El patio quedó inmóvil. Un hilo de ceniza cayó desde el hombro del centinela.
Irae bajó el escudo.
—Creí que nunca iba a terminar.
Toren levantó la vista hacia los arcos. En uno de ellos, la manta seguía moviéndose.
—Entonces vamos a hacer algo que no haga ruido.
Resultado a15_boss_defeated, centinela inactivo tras combate, área requiere revisión, memoria «el primer silencio». El motor asigna hito/recompensa únicamente si autorizada, una vez. END.
## A15.S07C · La manta al otro lado
En el refugio alcanzado, Irae se quitó el escudo y lo dejó junto a la puerta.
—No ganamos hoy —dijo, si hubo derrota. Si retiro antes del combate: «Hoy no entraremos».
Toren sirvió agua de las provisiones disponibles.
—La fortaleza tiene más de una puerta. Habrá que recordar eso.
Resultado a15_retreat_or_defer con motivo real separado (defer/retreat/defeat); jefe activo o estado real, memoria «la manta al otro lado». Sin muerte permanente, sin reiniciar progreso del personaje. END.
## A15.END · Una cama más
Si refugio seguro y disponibles, los vecinos dispusieron otra manta. Irae señaló el lugar.
—No es una cama, pero no cobraremos por la diferencia.
Si refugiados no confirmados, usar «Irae volvió a revisar la lista. —Todavía tenemos trabajo». No cerrar objetivos sin verificar.
## A15.R01 · La guardia del alba
Si a15_boss_defeated: Toren muestra puerta bajo inspección. —Está quieto. Eso es lo que sabemos.
Si contenido: Irae conserva el paso cerrado hasta revisión. —Mientras aguante, nadie lo abrirá por curiosidad.
Si retirada: reunir información visible, ofrecer reanudar desde checkpoint compatible o volver a S02 si nuevo encuentro autorizado; no reotorgar hito ni regenerar recurso por reabrir.
 
## Transiciones
| Origen | Acción | Destino | Resultado |
|---|---|---|---|
| S01 | A/B/O | S02 | pista |
| S02 | entrar / aplazar | S03 / S07C | encuentro |
| S03 | cobertura/junta | S04 o S07C | estado |
| S04 | evacuar/dispersar | S05 o S07C | estado |
| S05 | cierre/junta/retirada | S06 o S07C | preparación |
| S06 | cierre/derrota jefe/retirada | S07A/B/C | familia |
| S07A/B/C | cierre | END | memoria |
| END | retorno | R01 | estado |
Eco A08 con a08_gallery_secured: recordar contención sin confundir guardianes. A14 con a14_vey_met: no atribuir Orden al centinela sin prueba. Guion autor: inscripción no prueba juramento consciente; no confirmar origen. RB01 jefe poses reposo/impacto/oleada/vulnerable/inactivo, sprites de Irae/Toren, manta; RB02 recinto, corredor y refugio; RB04 vincular apoyos autorizados, no definir nuevos costes. QA de papel: victoria real por acción compatible, contención sin don, retirada, fallo de ataque, ausencia de arma/IA/red, ayuda externa tardía/duplicada, evacuación incompleta, hito idempotente, salida de mapa. No pruebas de motor ni placa.
