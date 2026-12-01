# RB-A17 · El nombre que dejó la nieve
Revisión 001 · Guion de papel, canon candidato. Volumen III: El juramento de los que regresan.
Fuentes: ESTANDAR_NARRATIVO, VOLUMEN_III, RB-A06, RB-A14, RB-A16, WORLD_ATLAS_RB_MAP_V001, NARRATIVE_V010, VOICE_V010, DUAL_AGENCY_V012.
Región: Cumbres de Aethor. Reutilizar localidades candidatas de A06: Tres Campanas y refugio de la Ladera; el Paso del Cuervo no se habilita por esta historia. Interior de archivo del campanero, escenario candidato sin nuevo nodo. Entrada: Tres Campanas descubierta, ruta válida, Edran y archivo accesibles; no exige A06 ni A14. Si A06 búsqueda pendiente, Edran prioriza esa tarea y la consulta se aplaza hasta que exista tiempo narrativo seguro. No resolverla fuera de pantalla. Estación fría, no imponer nevada si estado ambiental no coincide. [R] es nombre ficticio variable. NPC: Edran (campanero meticuloso, audición parcial, humor sobrio), Sorel (aprendiz), Mirea (encuadernadora itinerante, superviviente de expedición, desea recuperar su cuaderno sin que otros decidan por ella). Veyran solo aparece por referencia comprobada; no se fija su ubicación actual. Riesgo: acceso a terreno antiguo y disputa por custodia. Sin IA, don, arma o segundo jugador necesarios.

## A17.S01 · La hoja que faltaba
Edran tenía la costumbre de escribir los nombres de los viajeros en el margen izquierdo de sus libros. La razón era sencilla: cuando se derramaba el té, casi siempre lo hacía sobre el derecho.

Aquella mañana encontró una página arrancada.

—No es de ayer —dijo Sorel, señalando el color del papel.

—Lo sé. Ayer no teníamos libros de esta encuadernación.

Una viajera aguardaba en el banco, con una bolsa de cuero entre los pies. Había dejado los guantes junto al fuego. Uno estaba remendado con hilo rojo.

—Busco un nombre —dijo—. El mío.

Edran acercó el libro a la lámpara.

—¿Cuándo pasó por aquí?

—Hace años. Con una expedición que llevaba un estandarte gris. Éramos siete cuando salimos de este pueblo.

La viajera se presentó como Mirea. No añadió cuántos habían regresado.

### A17.S01.A · Escuchar a Mirea
—¿Qué espera encontrar?
Mirea apretó el guante.
—Una prueba de que estuve aquí antes de que otros empezaran a contar mi historia.
Guardar a17_mirea_request; no dar por probado su relato.
### A17.S01.B · Examinar el registro autorizado
Edran mostró la costura del cuaderno. Entre dos hojas había un resto de papel con una fecha parcialmente legible.
—Quien quitó la página no necesitó llevarse todo el libro.
Guardar a17_missing_leaf_seen; no atribuir extracción a Veyran.
### A17.S01.O · Observar
[R] vio que Mirea no se quitaba el guante remendado. Elegir A/B elegible según intención; no inferir lesión ni causa.
S02. Si A06 sigue pendiente y Edran no disponible: texto «Edran cerró el libro. —Tengo viajeros que localizar antes de sentarme a leer. Guarda el nombre. Volveremos a buscarlo». Guardar a17_deferred, salida libre/R01.

## A17.S02 · Los siete nombres
Mirea sacó de su bolsa una hoja protegida por dos tablillas. Había siete líneas, pero dos se habían borrado con la humedad. En una se leía Veyran.

Si a14_vey_met existe, insertar: «[R] recordó la voz tranquila del viajero del mercado y la hebilla de su manto». Sin hecho, «El nombre no le decía nada». Si solo conoce el emblema por A16, no reconocer a Veyran; únicamente si Mirea muestra un dibujo coincidente y autorizado, reconocer la forma, no su identidad.

—Él dirigía la expedición —dijo Mirea—. Después de aquello, empezó a decir que nadie debía volver a entrar en ciertos lugares.

—¿Qué ocurrió? —preguntó Sorel.

Mirea dobló el papel.

—No vimos todos lo mismo.

Contó que un cuaderno quedó en una caja de documentos del refugio de la Ladera. No sabía si seguía allí.

### A17.S02.A · Visitar refugio con Mirea
Requiere ruta validada, refugio accesible, Mirea consiente y no se compromete búsqueda A06. S03A.
### A17.S02.B · Contrastar documentos públicos con Edran
Requiere permiso y presencia. S03B.
### A17.S02.C · Respetar negativa o aplazar
Mirea guardó la hoja. —He esperado años. Puedo esperar a que el camino esté abierto.
Guardar a17_inquiry_pending; S05C. No conceder pistas adicionales.

## A17.S03A · El refugio de la Ladera
Solo narrar llegada tras viaje válido. Si ruta se interrumpe: «Mirea miró el sendero y volvió a guardar los guantes. —No pienso perder otro cuaderno por empeñarme en encontrar este». Retornar por ruta válida o pausa segura; a17_inquiry_pending, R01.

En el refugio, la caja estaba bajo un banco. Mirea pidió permiso al encargado antes de abrirla. Dentro había recibos de leña, mapas de tránsito y un cuaderno con manchas oscuras en el lomo.

Mirea pasó una página. Luego otra. Al llegar a la tercera, se sentó.

—Aquí está mi letra.

En el margen había una anotación: «Veyran pidió regresar. No todos estuvieron de acuerdo». Mirea la señaló.

—Esto lo escribí antes de bajar. No sé qué habría pasado si hubiéramos hecho caso.

Guardar a17_notebook_testimony solo si cuaderno accesible, permiso y anotación observada. La nota es testimonio contemporáneo, no prueba de causalidad. No confirmar que todo el grupo murió ni que Veyran ordenó continuar. Mirea recupera cuaderno únicamente si custodia autorizada y motor registra entrega. Si caja vacía o inaccesible, variante «Mirea volvió a cerrar la tapa. —No estaba aquí. Eso es todo lo que sabemos». Guardar a17_notebook_not_found, ir S04 sin evidencia.
 
## A17.S03B · El libro de los relevos
Edran localizó un registro de mantas y provisiones. En la fecha aproximada de la expedición, dos entregas habían sido anotadas en días distintos.

—Algunos volvieron antes que otros —dijo Sorel.

—O vinieron a buscar provisiones —corrigió Edran—. El libro no dice quién las llevó.

Mirea miró las dos líneas.

—Me basta con que no desaparezcan.

Guardar a17_supply_record_seen. No deducir recuento de supervivientes ni coincidencia exacta si fecha no comprobada. S04.

## A17.S04 · Lo que se escribe después
De regreso en Tres Campanas, o directamente en el archivo si rama B, Mirea dejó su hoja junto al libro de Edran. No quiso que la copia completa de su cuaderno circulara por otros pueblos.

—No necesito demostrar que Veyran es un monstruo —dijo—. Necesito que deje de hablar como si solo él hubiera estado allí.

Sorel tenía la pluma preparada. Edran le indicó que esperara.

### A17.S04.A · Conservar testimonio público limitado
Requiere Mirea consiente qué fragmento y Edran acepta custodiarlo; no publicar nombres ajenos no autorizados. S05A.
### A17.S04.B · Custodiar únicamente el relato privado
Con consentimiento de Mirea y custodio; no compartir texto ni detalle secreto. S05B.
### A17.S04.C · No registrar sin acuerdo o sin evidencia
Siempre viable; S05C. No usar don ni poder para revelar recuerdos privados.

## A17.S05A · El margen izquierdo
Sorel escribió una frase breve: «Hubo desacuerdo sobre el regreso de la expedición». Debajo dejó espacio para nuevos testimonios. Si no se obtuvo nota contemporánea, escribir «Mirea recuerda que hubo desacuerdo», atribución explícita.
Mirea leyó la línea y asintió.
—Ahora no tienen que creerme a ciegas. Solo tienen que saber que pueden preguntar.
Resultado a17_public_testimony_limited, fuente y alcance registrados; memoria «el margen izquierdo». No cambia por sí solo la Orden ni desbloquea secretos.
## A17.S05B · El hilo rojo
Edran envolvió el documento autorizado en una tela. Mirea lo guardó consigo o lo dejó bajo custodia acordada, según decisión real.
—No vine a escribir un libro sobre él —dijo—. Vine a recuperar algo que era mío.
Resultado a17_private_testimony_guarded; ubicación/custodia real separadas; memoria «el hilo rojo». No exponer contenido al mapa, otras instancias o IA sin permiso.
## A17.S05C · La página abierta
Edran dejó el libro abierto por la página incompleta.
—Si algún día desea volver, aquí estará.
Mirea se puso los guantes.
—Espero que para entonces haya aprendido a no derramar el té.
Resultado a17_inquiry_pending, evidencia existente conservada y consulta pendiente; memoria «la página abierta». Libre.
## A17.END · Antes de la partida
Mirea se detuvo bajo la campana inferior. Si su cuaderno fue recuperado, lo llevaba contra el pecho. Si no, solo llevaba su bolsa.
—Hace mucho que no me preguntaban qué recordaba yo.
Si apenas se conocieron y no hubo entrevista, variante: «Gracias por no dar por hecho lo que no sabes».
[R] vio cómo se alejaba por un camino validado, o cómo regresaba al banco si no existía ruta de partida. No decidir su destino sin estado autorizado.

## A17.R01 · Una segunda línea
Si consulta pendiente: Edran abre el registro solo cuando está disponible; Mirea confirma si quiere seguir. Texto «Sorel acercó la lámpara. —Esta vez tenemos sitio para escribir». Retomar S02 según ruta.
Si testimonio público: mostrar nueva evidencia únicamente si evento autorizado, no cambiar relato original. «Edran señaló el margen. —Una línea no explica una expedición».
Si privado: «Mirea tocó el guante rojo. —Lo que te conté sigue siendo mío». No divulgar ni volver a solicitar contenido automáticamente.
 
## Transiciones y continuidad
| Origen | Acción/condición | Texto/destino | Efecto |
|---|---|---|---|
| S01 | A/B/O, Edran disponible | S01.A/B → S02 | pista real |
| S01 | búsqueda A06 prioritaria | aplazamiento → R01/libre | a17_deferred |
| S02 | ruta refugio y permiso | S03A | evidencia si encontrada |
| S02 | consulta archivo | S03B | registro parcial |
| S02 | no acceso/aplazar | S05C | pendiente |
| S03A/B | evidencia o ausencia | S04 | fuente y custodia |
| S04 | publicar limitado / custodiar / aplazar | S05A/B/C | familia |
| S05A/B/C | cierre | END | memoria |
| END | regreso | R01 | continuidad |
Autor reservado: Mirea propone una perspectiva nueva del pasado de Veyran. Su testimonio no fija autor de página arrancada, causa del incidente, destino de siete viajeros ni origen de Vestigio. No contradice dossier VOLUMEN_III. RB02 reutiliza localidades de A06 aún candidatas; archivo interior requiere día/noche coherentes con norma visual, sin cambio geométrico. RB01 reutilizar Edran/Sorel; Mirea nueva candidata; RB04 no hay poder obligatorio ni lectura de memoria. Cues: papel, guantes, té, campana opcional visual. QA documental: A06 pendiente, Veyran no conocido, A16 solo emblema, permiso negado, cuaderno ausente, camino bloqueado, relato privado, sin don/IA/red. Sin prueba en motor/placa.
