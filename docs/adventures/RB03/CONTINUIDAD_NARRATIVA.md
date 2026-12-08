# RB03 — Registro de continuidad narrativa v001
Fecha: 2026-12-01. Documento rector de control editorial, complementario a ESTANDAR_NARRATIVO. No canon nuevo, ni firmware.
El propietario requiere coherencia permanente del estilo, guion, ambiente, configuración, mapa e historia general. Antes de incorporar cada lote, revisar esta matriz y las fuentes vigentes; agregar filas por aventura, no inventar canon para llenar vacíos.

## Fuentes de verdad
- Historia, mitología y lenguaje: [atlas](../../WORLD_ATLAS_RB_MAP_V001.md), [mitología](../../MYTHOLOGY_V08.md), [narrativa](../../NARRATIVE_V010.md), [voces](../../VOICE_V010.md), [decisiones](../../DECISIONS.md).
- Geografía: [grafo regional](../../../design/maps/eldrath-graph-v001.json), [catálogo de localizaciones](../../ELDRATH_LOCATION_CATALOG_V001.md), [norma visual](../../ENVIRONMENT_VISUAL_QA_STANDARD_V001.md). Revisar versiones posteriores si existen. No modificar grafo por conveniencia del guion. Las localidades candidatas permanecen pendientes de RB02.
- Identidad y agencia: [IDENTITY_V07](../../IDENTITY_V07.md), [DUAL_AGENCY_V012](../../DUAL_AGENCY_V012.md), [ENCOUNTERS_V012](../../ENCOUNTERS_V012.md), [CIRCLE](../../CIRCLE.md); no atribuir capacidades ni decisiones por raza/casta.
- Narrativa publicada: [biblioteca RB03](README.md), [Volumen II](VOLUMEN_II.md), [Volumen III](VOLUMEN_III.md), [piloto](../../PILOT_V010.md). Contrastar estados reales de cada escena, no solo resumen del capítulo.

## Puerta de consistencia obligatoria por lote
1. Lugar y ruta: ID, nombre exacto, región, bioma, servicios, aristas, acceso condicionado, escena interior vs nodo regional. Si no existe, marcar propuesta; no teletransportar.
2. Ambiente: arquitectura, materiales, paisaje, cultura y vestigios del catálogo. Estado de luz y clima de escena; versión día/noche obligatoria con misma geometría según RB02, incluso interiores. Si trama exige noche, programar evento ficticio, no alterar reloj real ni obligar espera real.
3. Personaje: identidad, oficio, voz, relaciones, estado, presencia, conocimiento y permisos. Diálogo y acción tienen variante si no conoció al personaje o si está ausente. No fijar nombre del Raider por arquetipo.
4. Cronología: precondiciones y consecuencias de aventuras previas; separar hechos históricos, estado presente, rumores y secretos. Registrar qué se revela, a quién y con qué evidencia. No borrar derrotas, cambios de rutas, custodias ni objetos.
5. Configuración y reglas: poderes, técnicas, don, inventario, modo clásico, consentimiento y cooperación de versiones vigentes. No inventar efecto ni coste. IA opcional no decide hechos. Diferenciar propuesta de requisito aprobado.
6. Guion y estilo: verificar ramas completas, tensión, variedad, voces, cierre emocional, continuidad sensorial y legibilidad. No repetir esquema de conflicto/negociación/retirada por rutina. Mantener voz propia y revisar calidad con rúbrica, sin proclamar nota aprobada sin revisión.
7. Publicación: comprobar archivos remotos, enlaces y referencias; identificar QA documental, técnico y humano por separado. No dar por producidos los assets ni por probadas las aventuras.

## Matriz del lote A17–A19
| Aventura | Región / nodo / ruta | Vínculos condicionados | Hechos nuevos y restricciones | Estado de continuidad |
|---|---|---|---|---|
| A17 | Cumbres de Aethor; Tres Campanas/refugio de la Ladera reutilizados de A06, candidatos; archivo interior candidato | A06 búsqueda pendiente prioriza rescate; A14 a14_vey_met permite reconocer persona; A16 emblema solo si coincidencia observada | Mirea ofrece testimonio limitado, no causalidad; a17_public_testimony_limited, a17_private_testimony_guarded, a17_inquiry_pending | Región cotejada; rutas RB02 pendientes |
| A18 | Encrucijada, santuario; mercado-santuario o santuario-puente si acceso válido; torre anexo interior candidato | A04 song_tower/valley o patrón observado permite eco, no identidad de vestigios | a18_return_known, a18_service_exit_used, a18_exploration_deferred; no altera Atalaya, Cripta ni grafo; cuaderno y permiso independientes | Nodos y aristas comprobados en JSON; laberinto interior pendiente RB02 |
| A19 | Encrucijada, linternas; campamento-linternas, vado-linternas, puente-linternas condicional | A03 entrega solo si real; A04 vínculo Lume; piloto y A16 memorias de Ressa/Basto y compañero solo si ocurrieron; A01/A15 recuerdos autorizados | a19_story_shared/listened/quiet_evening, a19_evening_seen; no recompensa obligatoria, no festival por reloj real | Nodos y aristas comprobados; plaza candidata, nueve voces de muestra, variaciones pendientes |

Pruebas documentales ejecutadas en este lote: lectura del grafo regional, pertenencia de los seis IDs santuario, mercado, puente, linternas, campamento, vado; existencia de las cinco aristas indicadas; condición bridge_state de santuario-puente y puente-linternas. Las tres comprobaciones pasaron. Se revisó manualmente la correspondencia con catálogo y dossier de Veyran y se corrigieron variantes de presencia/ausencia de Laro, emblema y recuerdos A16. No equivale a validación exhaustiva de grafo de escenas, canon definitivo, puntuación de rúbrica, motor o hardware. No se modificó el mapa. Faltan rutas regionales de Aethor, geometría interior, assets día/noche y QA de instancias.

## Lote de arcos personales P01.C1–C3
| Capítulo | Geografía y ambiente | Historia, identidad y continuidad | Estado |
|---|---|---|---|
| P01.C1 | bruma, clima condicionado; arboleda de Sylvar solo recuerdo candidato | semilla dormida veinte años según piloto, dos variantes de origen no acumulables; mentora Nara candidata; Tovan no nombre fijo; no reiniciar piloto | nodo comprobado, origen no navegable |
| P01.C2 | linternas, huerto interior candidato; sin nuevas aristas | palabra solo si piloto la reveló, Oren candidato y presente al entrar, ayuda no causa germinación; A19 opcional | nodo comprobado, escena RB02 pendiente |
| P01.C3 | mismo huerto de linternas, tarde ficticia; problema local de agua no es A13 Lunareth | pacto de cuidado como hipótesis, señal opcional solo si efecto autorizado, tres cierres sin moral obligatoria; refugio final y palabra reservados | nodo comprobado, reglas/efecto material pendientes |
Verificación de papel: bruma y linternas existen en el grafo regional y se conserva su uso. No se añaden aristas ni rutas de origen. Se cotejó edad, encargo, duración de latencia y revelación del piloto con CHARACTERS_V06/IDENTITY_V07. Se corrigieron variantes de clima y presencia de Oren. Cotejar cada nuevo arco con su identidad, historia y voz; no transferir recuerdos por pertenecer a la misma raza. Revisión literaria humana, assets, validación exhaustiva de estados y motor pendientes. No se ha probado en hardware.

## Lote P02 y P03 — orígenes contrastados
| Arco | Geografía | Continuidad e identidad | Estado |
|---|---|---|---|
| P02 Neris | cruce, campamento, vado, linternas; rutas campamento-vado/linternas | dos variantes de demora, cinta existente; A16 amenaza pendiente bloquea salida; mérito disputado se aclara con testimonio, no perdón obligatorio | nodos/aristas comprobados; NPC y escenas candidatos |
| P03 Saeryn | santuario, linternas, atalaya; itinerario por mercado/cruce/bosque/vado o puente condicionado | dos variantes de observación; carta y mentor desaparecido; no confundir torre A18 con atalaya; no atribuir palabra del piloto ni causalidad con A04 | nodos/aristas comprobados; observatorio solo recuerdo candidato; evidencia y reglas pendientes |
Comprobaciones ejecutadas: nueve IDs de nodo, diez aristas existentes y dos condiciones bridge_state; todas pasan. Correcciones documentales de ausencia de Talven/Sena y comparación de evidencia. No se modificó el mapa. Faltan validación de estados de escenas, revisión literaria humana, variantes de identidad exhaustivas, combate y recursos físicos. Ambos guiones tienen tres capítulos; no contabilizar como nuevas aventuras generales.

## Lote P04 y P05 — fortaleza y tradición
| Arco | Geografía y ambiente | Continuidad, configuración e historia | Estado |
|---|---|---|---|
| P04 Rhydan | posada, campamento, vado, linternas; campamento-linternas, vado-campamento, vado-linternas | refugio original distinto de campamento, solo memoria; llave existente, evacuación autónoma y mensaje; A16 activo impide encuentro; delegación no confirma llegada | cuatro nodos y tres aristas comprobados; nuevos NPC/escenas candidatos |
| P05 Maelor | Aethor en recuerdo; Lunareth, Casa de las Acequias/Huertos del Alba de A13; sala ceremonial interna candidata | cuenco agrietado y ceremonia interrumpida; ramal ritual distinto de fallo A13, emergencia prioritaria; revelación condicionada a evidencia; sin cambio de caudal por texto ni nueva ruta | macroregión y localidades cotejadas con atlas y A13; mapa navegable Lunareth no validado |
Comprobaciones ejecutadas: cuatro IDs de nodo, tres aristas, presencia de Lunareth en atlas y dos localidades de A13, todas pasan. Se ajustaron accesos a escena, presencia de Maela/Mirna, fuentes de testimonio y límites de verificación. Revisión documental, no prueba de estados, motor ni placa. Día/noche y geometría según RB02; no modificar mapa, reglas ni canon definitivo. Dos arcos, seis capítulos de papel; total cinco arcos y quince capítulos personales. Catálogo general intacto. 

## Revisión literaria P04/P05 v002
A petición del propietario se enriquecen pasajes de los seis capítulos, sin cambiar geografía, ramas ni efectos. P04: llave, silencio, memoria del refugio, reencuentro y ayuda compartida; P05: contraste cultural, cuenco y jarra, motivación de Mirna e Ivala, goteo condicionado y ritual consentido. Detalles nuevos de recuerdo y costumbres son propuestas, no canon definitivo ni requisito de assets. Estándar v005 exige segunda pasada literaria y lectura de prosa visible por ruta. Pendiente separación exhaustiva de metadatos y texto, revisión humana, QA de motor y placa, revisión gradual del resto de catálogo.

## Revisión literaria P01–P03 v002
Se enriquecieron 44 pasajes de los nueve capítulos existentes en cinco manuscritos. P01 conserva veinte años de latencia, palabra reservada, origen variable y señal opcional; P02 conserva cinta, dos recuerdos, tres pulsos y desenlaces, recuentos y autoría condicionados; P03 conserva atlas, mentor sin destino confirmado, observación negativa local, límites de publicación y rutas por grafo. Se revisaron variantes de ausencia de caja, Oren, Sena, salida y posición de viajeros. No se añaden aristas ni se cambian efectos o reglas. Detalles literarios nuevos candidatos. No se ejecutaron pruebas de motor o placa ni revisión humana exhaustiva. Revisión de texto visible/controles y aventuras generales pendiente.

## Lote P06/P07 — juramento y memoria
| Arco | Geografía | Continuidad y límites | Estado |
|---|---|---|---|
| P06 Kaedra | cruce, mercado, bosque, vado, campamento, linternas; puente solo según bridge_state; Valdren recuerdo candidato | medalla y caravana de origen; orden de escoltas distinta de Orden del Umbral; testimonio parcial, no autor del cambio ni destino completo; A14/A16 activos impiden encuentro afectado | nodos y rutas cotejados, evento y NPC candidatos |
| P07 Orven | mercado, santuario, posada; mercado-santuario, posada-mercado; archivo/aldea de Aethor solo memoria | códice, Hald, Belka; coincidencias no prueban aldea, registros modificados solo con referencia y dos versiones; A17 y A18 independientes, A14 activo bloquea consulta | nodos y rutas cotejados, documentación y NPC candidatos |
Comprobación ejecutada: nueve nodos, once aristas y tres condiciones bridge_state (cruce-puente, puente-linternas, santuario-puente), todas presentes y correctas. Segunda pasada editorial v005 y correcciones de variantes de género, amenaza/recuento, avisos, evidencia y recuerdo de origen. Se mantienen reglas y mapa; no validar escenas interiores ni rutas regionales por esta revisión. Separación de manuscrito/control iniciada en cada escena; extracción completa, revisión humana, motor y placa pendientes. Total siete arcos, 21 capítulos personales.

## Lote P08/P09 — orientación y pertenencia
| Arco | Geografía | Continuidad y límites | Estado |
|---|---|---|---|
| P08 Elira | posada, cruce, bosque, vado, campamento, linternas; puente únicamente recorrido posterior condicionado | mapa heredado y brújula sin norte fiable; testimonios distintos de experiencia y acceso; no confirmar ruta imposible, efecto de Trama ni memoria recuperada; A02/A14/A16 activos limitan acceso | rutas cotejadas, referencias escénicas/NPC candidatos |
| P09 Siven | posada, mercado, cruce, bosque, vado, campamento, linternas; puente/santuario solo itinerarios habilitados; Sylvar recuerdo | bolsa de identidad y lotes ordinarios separados; procedencias y transferencias comprobadas; no germinación, restauración de bosque ni relación causal P01/P05/A07/A13; A14/A02/A16 activos limitan acceso | rutas cotejadas, mesa de intercambio y NPC candidatos |
Comprobación ejecutada: nueve nodos, doce aristas, tres condiciones bridge_state; VOICE_V010 confirma Elira Nival y Siven Silvestre. Se corrigieron itinerarios C2, evidencia parcial, presencia, custodia, viento y reanudación. Sin cambios de mapa ni configuración. Segunda pasada editorial durante autoría v005, sin afirmar revisión humana exhaustiva. La colección cubre nueve arquetipos con 27 capítulos personales; no todas las variantes ni campaña completa. Pendientes recursos, extracción de texto/control, grafo ejecutable y hardware. 

## Lote A20/A21 — acción épica, Volumen IV
| Guion | Geografía | Hechos y restricciones | Estado |
|---|---|---|---|
| A20 | bosque, cruce-bosque/bruma-bosque/bosque-vado | cueva interior candidata distinta de cripta; A02 activo limita acceso; Hilandera, Edris/Fen candidatos; jefe derrotado/expulsado/escape/retirada, rescate independiente | nodo y tres aristas cotejadas; anclas, mapa interior y salida pendientes |
| A21 | Bastión de Valdren: Plaza del Primer Sol, Pasaje de los Postigos, Mirador de las Grullas | localidades A09 candidatas, no alterar reflector/horario; Hessa/Teren condicionados, Sarel y saqueadores candidatos; no vincular Orden/Veyran; derrota/repulsión/evacuación/retirada, recuento independiente | nombres cotejados A09; navegación/anclas pendientes |
Matriz saga: 19 IDs de hecho referenciados en 13 manuscritos existentes comprobados por búsqueda textual, ninguno ausente. No prueba ejecutable ni aprobación de correlación causal. Estándar v006, revisión de amenaza previa, resultados reales, rescate y presencia; cinco pulsos máximo. 21 nuevos guiones más piloto, 60 familias generales, tres variantes cotidianas A19; nueve arcos y 27 capítulos personales. Sin cambios en mapa ni motor. Validar escenarios, recuperación, sprites/efectos, balance, lectura y hardware antes de habilitar.

## Lote A22/A23 — cacería y escape
| Guion | Geografía | Continuidad | Estado |
|---|---|---|---|
| A22 | Ashkar, Umbral de las Brasas/Camino de los Vasos/Refugio de la Piedra Hueca A10 | Sada/Orel reutilizados; Ivara y Quebravientos candidatos; A10 activo impide episodio afectado; no confundir bestias A02/A10; victoria/repulsión/escolta o escape/retirada, recuento independiente | tres localidades y NPC cotejados; anclas H/B/E/P, ruta regional y escape pendientes RB02 |
| A23 | Drakhar, Galería del Hierro Dormido/Sala de los Yunques A08 | Varek reutilizado; Neria candidata; corredor distinto de sala del centinela, no modificar a08_gallery_secured; escape completo/parcial/retirada, copia independiente | dos localidades y Varek cotejados; anclas E/U/G/D/P/S, geometría y recuperación pendientes RB02 |
Revisión documental: nombres cotejados contra A08/A10; cinco pulsos máximo, resultados antes de animar, salida/recuento independientes, sin arma/don/IA/red obligatorios. Correcciones de presencia y prosa visible realizadas. No validación ejecutable ni de mapa regional. 23 guiones nuevos más piloto, 67 familias, 27 capítulos personales. RB05/Rig Lab requerimientos incrementales, no diseños aprobados.

## Lote A24/A25 — duelo y defensa del valle
| Guion | Geografía | Continuidad | Estado |
|---|---|---|---|
| A24 | cruce, puente solo acceso autorizado | piloto y bridge_state intactos; Daran candidato distinto de Ardan; duelo voluntario en explanada, no arco, sin contacto si sin equipo | anclas y modalidad práctica pendientes |
| A25 | linternas, acceso por aristas existentes | A16/A19 activos limitan entrada; Ressa/Lume condicionados; Ildren y grupo de criaturas candidatos; no asociar ataque con Veyran/Trama; evidencia pública y ecos separados de victoria | anclas, conciliación RB05 y recuperación pendientes |
Ocho nodos, siete aristas y tres condiciones bridge_state presentes en JSON. Trece IDs de ecos de A25 presentes en matriz de saga; cotejo documental, no evaluación de ejecución ni aprobación de correlación causal. 25 guiones nuevos más piloto, 75 familias generales y 27 capítulos personales. Sin cambios a mapa, motor ni firmware. Revisión humana, modalidades, mapa escénico, assets, rig y placa pendientes.
