# RB-A25 · La noche del último farol
Revisión 001 · Volumen IV · Episodio común candidato de La memoria de los caminos · Guion de papel, estándar v006.
## Ficha y límites
Encrucijada, Valle de las Mil Linternas (linternas). Refugio comunitario y plaza/huertos son anclas interiores candidatas, no nodos nuevos. Acceso por campamento-linternas, vado-linternas, puente-linternas (bridge_state válido), o linternas-atalaya/linternas-cripta si descubierto y permitido; no exigir esas dos rutas de riesgo. No modificar grafo. Ressa y Lume reutilizados, solo si presentes y conversación autorizada; NPC candidato Ildren, encargado del almacén, acostumbra contar provisiones por nombres de familias. [R] instancia local, [C] otros Raiders consentidos y presentes de verdad. A16 o A19 activos en área afectada se completan o aplazan explícitamente antes de activar A25. No repetir barrera A16 ni festival A19. Si Ressa no conoce al Raider, presentación independiente. Amenaza: grupo de criaturas nocturnas de lomo bajo y extremidades largas, provisionalmente llamadas Corredores de Sombra por habitantes; RB05 puede reutilizar criatura aprobada compatible tras conciliación, no imponer nuevo diseño ni afirmar origen/magia. No atribuir ataque a Veyran, Trama ni Orden. Cinco pulsos máximo; defensa de refugio, oleadas y contragolpe, evacuación opcional. Episodio común que ofrece evidencia pública de discrepancias de tránsito, no requiere ningún arco personal ni victoria previa. Sin arma/don/IA/red/otro Raider necesarios para defensa ordinaria/evacuación. 
Anclas escénicas candidatas: P plaza, A almacén, R refugio protegido, H borde de huertos, S acceso seguro del valle. Enlaces P-A, P-R, P-H, R-S, P-S solo si RB02 aprueba; posiciones de defensa y retirada antes de habilitar. No crear servicios nuevos automáticamente. Noche de evento ficticio, no hora real; variante de luz accesible. El peligro no avanza en pausa. Si no existe recuperación segura, bloquear evento.

## A25.S01 · Las señales que no concuerdan
**Manuscrito**
En el Valle de las Mil Linternas, la tarde terminaba despacio. Las ventanas se encendían una tras otra, y el reflejo de las primeras lámparas atravesaba el río en pequeñas líneas que la corriente deshacía antes de alcanzar la otra orilla.

En una mesa de la plaza, Ressa había extendido varios avisos de tránsito. Lume sostenía los extremos para que no se levantaran con el viento.

—Este dice que el refugio está abierto —dijo Ressa.

—Y este, que no admite viajeros por el camino del vado.

—Los dos llevan la misma fecha.

Ildren llegó del almacén con un manojo de llaves.

—Si vienen por el camino que conocen, tenemos sitio para ellos. Si no vienen, tendré que averiguar a quién estamos esperando.

[R] examinó los avisos desde la mesa autorizada. No había nada extraordinario en dos mensajes que se contradijeran. Lo extraño era que los responsables que los habían copiado aseguraban haber seguido las indicaciones que conocían.

**Control:** los avisos son documentos nuevos de evento, autorizados y cotejables, no cambian accesos del motor. Ressa/Lume/Ildren presentes o aplazar. Si la fecha no es legible, sustituir por «Los dos se refieren al mismo tramo». Guardar a25_public_notice_conflict_seen solo cotejo efectivo; no inferir sabotaje ni Desvanecimiento. Si no hay prueba, guardar a25_notice_inquiry_pending.
A. Comparar los dos avisos públicos. «[R] señaló la discrepancia y dejó las fechas tal como figuraban». a25_notice_comparison_saved si autorizado.
B. Preguntar a los responsables de refugios. «Lume recordó las señales que utilizaban. Ressa separó lo que habían visto de lo que les habían contado». a25_public_custom_account.
O. Resolver elegible; no ambas evidencias por defecto. Si no acepta investigar, puede descansar o marcharse antes del encuentro; S09D con motivo defer.

## A25.S02 · El farol que cayó
**Manuscrito**
Una lámpara cayó en el borde de los huertos.

Al principio nadie le dio importancia. Ildren recogió las llaves. Lume miró hacia el lugar donde la luz había desaparecido.

Entonces se oyó un grito.

Una silueta larga salió de entre las plantas, atravesó el borde del sendero y se detuvo bajo otro farol. Una segunda sombra se movió detrás. La primera levantó la cabeza. Sus ojos no buscaban la luz, sino el movimiento de las personas que se apartaban.

—¡Al refugio! —gritó Ressa.

Ildren miró el almacén, después el camino por el que estaban llegando los últimos viajeros.

—¡Hay gente todavía fuera!

**Control:** última frase solo si personas fuera confirmadas, si no «¡Comprobad el acceso!». Grupo de amenaza 1–3 siluetas visibles según ENCOUNTERS; no fijar número total sin estado. No afirmar que criaturas causaron avisos contradictorios. Entrada al combate solo si posiciones y salidas válidas. Si no, retirada ordenada/pausa S09D/S10. 
### S02.LOCAL
Ildren señaló la puerta del refugio. «—Yo puedo ocuparme de quienes lleguen aquí». Ressa indicó el corredor que realmente conocía. Lume permanece en zona segura salvo acción ordinaria consentida. No exigir acompañante jugador.
### S02.CIRCLE
Si [C] ya está en linternas con consentimiento de encuentro, [C] se reúne en la posición confirmada. «Ressa les mostró el acceso. —No hace falta que estemos todos en el mismo sitio». Cada Raider conserva su intención; asignaciones propuestas, no órdenes. Si oferta de ayuda remota, mostrar solo en interfaz del Guía, nunca narrar presencia física. Si desconexión/rechazo, LOCAL sin esperar. Máximo de soporte externo candidato según ENCOUNTERS, confirmación y coste, idempotencia encounter_id/phase_id/version/event_id.

## A25.S03 · La primera oleada (pulso 1)
**Anuncio:** criaturas avanzan hacia H-P o tramo seguro de P, objetivo proteger corredor.
**Manuscrito**
La primera figura cruzó el borde del huerto. [R] vio cómo otras sombras se movían detrás, solo si presentes.
A. Sugerir sostener posición de cobertura y abrir paso a R. Éxito «[R] mantuvo libre el acceso. Ildren indicó la puerta a los viajeros que podían alcanzarla». a25_corridor_ready; recuento independiente. Fallo «La criatura ganó espacio junto al paso. Ildren llamó a los vecinos desde el refugio».
B. Sugerir repeler la primera oleada mediante acción compatible. Éxito «La primera criatura retrocedió. El grupo perdió terreno junto al huerto». a25_wave1_repulsed si motor confirma. Fallo «Las figuras permanecieron en el borde de la plaza».
O. Motor resuelve elegible. BARRIER solo efecto confirmado. S04 o retirada.

## A25.S04 · Las puertas del almacén (pulso 2)
**Anuncio:** segunda amenaza intenta ocupar A/P; no fuego real ni destrucción automática. Objetivo defender acceso a almacén o preservar salida.
**Manuscrito**
Ildren oyó un golpe junto al almacén y volvió la cabeza.
—¡No dejéis que nos separen de la puerta!
[R] vio una criatura avanzar hacia el tramo que unía la plaza con el refugio.
A. Sugerir recuperar espacio junto al acceso si posición y capacidad válidas. Éxito «[R] obligó a la amenaza a apartarse del corredor». a25_access_held. Fallo «El acceso siguió bajo amenaza».
B. Sugerir escoltar a Ildren o personas presentes hacia R, con consentimiento. Éxito «El grupo alcanzó la puerta protegida». a25_people_moved con cantidad real. Fallo «Todavía faltaba comprobar el último tramo».
O. Resolver viable. ANCHOR solo elemento marcado y efecto válido; no cerrar salida ni inmovilizar oleada completa. S05 o S09D/S10.

## A25.S05 · La línea de las linternas (pulso 3)
**Anuncio:** grupo se aproxima a P-R, amenaza al corredor; mostrar estado de refugio y recuento.
**Manuscrito**
Los faroles dibujaban sombras largas sobre la plaza. Una de ellas se movió en sentido contrario a las demás.

—¡A tu lado! —gritó Ressa, si posición y presencia permiten advertir.

[R] vio la criatura acercarse. Más allá, el acceso al refugio seguía visible, si no estaba bloqueado.
A. Sugerir defender corredor desde posición firme. Éxito «[R] rechazó el avance. Los viajeros que podían desplazarse ganaron espacio». a25_corridor_held. Fallo «El grupo tuvo que volver a la cobertura».
B. Sugerir aprovechar la dispersión para contraatacar si capacidad y ventana válidas. Éxito «La oleada perdió su posición junto al paso». a25_counter_window. Fallo «Las criaturas recuperaron el espacio».
C. Retirada organizada a R/S o itinerario regional válido, nunca atravesar amenaza. S09C solo evacuación confirmada, S09D/S10 si parcial o sin salida.
O. Resolver. Apoyo externo confirmado únicamente según presupuesto; texto percibido del efecto, no voz ni aparición de Guía. S06.

## A25.S06 · La plaza no está sola (pulso 4)
**Anuncio:** último grupo activo avanza desde H o borde confirmado. Si neutralizado, cierre temprano según estado. No inventar criatura adicional.
**Manuscrito**
[R] oyó el golpe de una puerta al cerrarse en el refugio, si cierre confirmado. Ildren seguía contando nombres, si estaba allí. La amenaza volvió a acercarse a la plaza.
LOCAL: «Ressa señaló el último tramo libre. —¡Por aquí!».
CIRCLE: solo si [C] realmente presente y acción confirmada, describir posición y acción propia del compañero sin atribuir ataque no ejecutado. Si no, usar LOCAL o texto de [R] sin NPC ausente.
A. Sugerir sostener defensa y reagrupar viajeros. Éxito «El grupo alcanzó la posición protegida». a25_evacuation_progress, a25_evacuation_complete solo recuento objetivo completo. Fallo «Todavía faltaba gente por localizar», únicamente si recuento incompleto.
B. Sugerir preparar contragolpe contra oleada activa. Éxito «Las criaturas se apartaron del centro de la plaza». a25_finish_window si válida. Fallo «El avance no se detuvo».
O. Resolver. HEAL/SPIRIT_ASSIST solo efecto/coste real. S07 o salida temprana.

## A25.S07 · El último farol (pulso 5)
**Anuncio:** amenaza final visible, objetivo según estado. No convertir todas las criaturas en un jefe único.
**Manuscrito**
En el centro de la plaza seguía encendido un farol, si observado. Debajo, la última figura activa levantó la cabeza.

[R] vio el espacio que quedaba para responder.
A. Sugerir contragolpe decisivo si ventana y capacidad compatible. Éxito confirmado «La última amenaza dejó de avanzar. [R] comprobó que el grupo ya no ocupaba el paso». S09A solo toda oleada neutralizada y perímetro defendido. Fallo «La amenaza permaneció activa. [R] volvió a buscar cobertura».
B. Sugerir repeler oleada sin derrota total, si salida de criaturas válida. Éxito «Las figuras retrocedieron hacia los huertos y desaparecieron del tramo». S09B solo retirada confirmada. Fallo «Las criaturas mantuvieron el acceso bajo amenaza».
C. Completar evacuación a R/S, o salir por ruta regional validada. «[R] acompañó a quienes podían alcanzar el corredor». S09C si objetivo colectivo completo y [R] seguro. Si parcial, S09D/S10. No fingir llegada.
O. Resolver. Si agotamiento o ninguna acción viable, S10. No sexto pulso obligatorio. No reactivar amenaza neutralizada. Daño, condición y recursos solo según motor.

## A25.S09A · La plaza que sostuvo su luz
El polvo se asentó sobre las piedras. El grupo atacante había dejado de ocupar la plaza.
Si Ressa presente, miró los faroles. 
—Nos han dado trabajo para mañana.
Ildren levantó las llaves, si presente.
—Mañana tengo que contar las cestas. Hoy me conformo con contar viajeros.
**Control:** a25_refuge_defended solo neutralización y perímetro comprobados; sin afirmar exterminio, bienes intactos ni todos a salvo. Si queda gente pendiente, traslado ordinario válido antes de epílogo, resultado separado.

## A25.S09B · Cuando las sombras se marcharon
Las criaturas se perdieron de vista más allá del borde del huerto. [R] esperó hasta comprobar que habían abandonado el acceso. 
Si Lume presente: —Dejaremos encendidos los faroles que podamos. No sabemos si volverán.
**Control:** a25_wave_repulsed; retirada comprobada, no victoria ofensiva ni seguridad permanente. Recuento independiente.

## A25.S09C · La casa de las voces
Dentro del refugio, las conversaciones comenzaron a distinguirse del ruido de fuera. Ildren, si presente, comprobó la lista.
Si recuento completo del objetivo: —Están aquí.
[R] miró hacia el acceso. No sabía si la plaza había quedado libre.
**Control:** a25_evacuation_secured, objetivo y llegada reales; amenaza sigue según estado, no victoria ficticia.

## A25.S09D · El camino que queda
Si no se inició: «Ressa conservó los avisos para otra ocasión».
Si retirada/derrota y zona segura alcanzada: «[R] dejó atrás la plaza y conservó las fuerzas que le quedaban. Todavía había lugares que comprobar». 
**Control:** a25_retreat_or_defer con motivo, posición, condición y recuento reales. No muerte fuera de pantalla. Si no llegó a posición segura, S10. No afirmar evacuación total ni destruir refugio por texto.

## A25.S10 · Una luz protegida
[R] permaneció en el tramo firme. La salida aún necesitaba comprobarse.
**Control:** checkpoint, sin daño por tiempo real. Recuperación ordinaria autorizada antes de habilitar: verificar corredor desde zona segura, éxito «El acceso volvió a distinguirse», fallo «El paso seguía sin comprobar»; avanzar solo si abierto, éxito «[R] alcanzó el lugar protegido», fallo conservar checkpoint. S09C/D según resultado real; no reset de oleadas ni recursos.

## A25.END · Dos avisos, una pregunta
**Control:** cierre seguro. No exigir victoria ni recuperar los documentos de una plaza todavía peligrosa. Si avisos accesibles y responsables presentes, retomar investigación; si no, cita pendiente.
**Manuscrito público, suficiente para jugador sin arcos**
Si Ressa presente y avisos disponibles, volvió a colocarlos sobre la mesa. Si falta algún responsable, adaptar a consulta con custodio autorizado presente o aplazar sin diálogo atribuido.
—Antes de que empezara todo, teníamos una pregunta.
Si diferencia cotejada, Lume señaló la línea correspondiente. Si no, «Lume señaló los dos avisos. —Todavía tenemos que compararlos».
—Podemos preguntar a quienes los copiaron. No hace falta decidir ahora cuál de los dos dice la verdad.
[R] conservó la referencia del tramo y la fecha que realmente constaba.
**Variante sin documentos:** «Ressa anotó qué avisos faltaba consultar. —Los buscaremos cuando podamos acceder al lugar». Si Ressa ausente, conservar solo pregunta propia, sin atribuirle anotación.
**Ecos opcionales, máximo uno por conversación, cada uno condicionado a hecho persistido y permiso de compartir. No exigirlos para cerrar.**
- P01 p01_multi_hand_note_seen: «[R] recordó dos marcas de manos distintas en unas notas. Pidió conservar ambas versiones».
- P02 p02_delay_record_seen: «[R] recordó un registro de tránsito y preguntó quién había anotado la demora».
- P03 p03_public_visit_record: «[R] preguntó por el alcance público de las referencias, sin revelar rutas reservadas».
- P04 p04_evacuation_account: «[R] recordó que los viajeros pueden organizarse sin que un solo registro recoja todo lo ocurrido».
- P05 p05_flow_link_confirmed: «[R] preguntó si la diferencia correspondía a una decisión de distribución local; no afirmó que fuera la misma causa».
- P06 p06_oath_discrepancy_seen: «[R] pidió comparar la formulación exacta de las dos indicaciones».
- P07 p07_archive_revision_confirmed: «[R] preguntó qué versión era anterior y quién podía cotejarla».
- P08 p08_route_walk_completed: «[R] distinguió el trayecto recorrido del que figuraba en el dibujo».
- P09 p09_exchange_records_seen: «[R] preguntó por las entregas que habían dejado de realizarse».
- A20–A23: si a20_travel_mark_account, a21_public_signal_account, a22_transit_warning_recorded o a23_service_record_account realmente existe, añadir «[R] recordó otra señal de tránsito y preguntó si podía compararse», sin declarar equivalencia. Si no hay permiso, recuerdo privado sin diálogo.
**Opciones finales**
A. Solicitar contraste público de avisos con responsables. «Ressa guardó la solicitud junto a los papeles que podía consultar». a25_notice_review_requested si recibida; si no, a25_notice_review_pending.
B. Registrar discrepancia en notas propias autorizadas. «[R] dejó dos líneas distintas, sin tachar ninguna». a25_notice_question_preserved.
C. Descansar o continuar por ruta válida. «La pregunta podía esperar hasta que el refugio estuviera en condiciones de atenderla». a25_inquiry_deferred.
**Hechos:** a25_seen; a25_common_saga_entry_seen solo conversación pública de contraste efectiva. No identificar origen de Desvanecimiento, no conectar ataque con contradicción, no desbloquear poder ni ruta. Si documentos perdidos, conservar investigación pendiente, R01. 
R01: Ressa «¿Qué avisos podemos comprobar hoy?», si presente; estado de ataque no se reinicia, nuevos avisos requieren evento escrito. No repetir recompensa o conocimiento por recarga. Los nueve arcos permanecen opcionales.

## Grafo y persistencia
| Desde | Condición | Destino |
|---|---|---|
| S01 | consulta/aceptar | S02 |
| S01 | aplazar | S09D |
| S02 | amenaza y ruta válidas | LOCAL/CIRCLE → S03 |
| S03–S06 | fase viable | siguiente |
| S03–S07 | neutralización/retirada confirmada | S09A/B |
| S03–S07 | evacuación objetivo completa | S09C |
| cualquier fase | retiro/fallo | S09D/S10 |
| S10 | recuperación confirmada | S09C/D |
| S09 | cierre seguro | END |
| END | retorno | R01 |
Si se aplazó antes de la amenaza, no narrar oleadas ni cierre de batalla; conservar consulta inicial y reanudar S01/S02 solo con estado real. Si tras neutralizar la amenaza quedan viajeros pendientes, traslado ordinario validado: éxito «Los viajeros alcanzaron el refugio», fallo «Todavía faltaba comprobar el paso», actualizar recuento sin inventar rescate. Cuatro familias principales, recuento, amenaza, recursos y evidencia independientes. Motor → guardar → animar → texto. Una intervención local/pulso, ayuda externa confirmada según CIRCLE, sin presencia simulada ni coste tardío. Guardar actores, versión, estado por instancia, consentimiento y observaciones. Si persona/objeto ausente sustituir por texto de posición/evidencia real, no inventar diálogo ni hecho. No castigo de ausencia. Sin IA texto completo; narrador no decide hechos.
## Producción y QA
RB05: Ildren candidato, reutilizar Ressa/Lume y bases de viajeros aprobadas; Corredores de Sombra demanda provisional de grupo, conciliar con catálogo antes de producir. Pose de alerta, avance, ataque, retroceso/retirada y neutralización según resultados; 1–3 siluetas visibles. RB02: plaza/huerto/refugio y anclas candidatas, día/noche misma geometría; salida válida, sin modificar puente ni A19. RB07/Rig Lab: plano general muestra corredor, amenaza y objetivo; secuencia breve por pulso tras persistencia, alternar plano de reacción y plano de impacto si clip aprobado; sin cine que invente posiciones, daño ni resultado. RB04: efectos de defensa y polvo compatibles, no poderes nuevos. QA papel: sin arcos, nueve ecos condicionados, sin NPC/arma/don/red, cooperación tardía, recuento parcial, cierre temprano, salida imposible, A16/A19 activos y puente cerrado. No compilación, arte, balance, hardware ni canon definitivo. 
