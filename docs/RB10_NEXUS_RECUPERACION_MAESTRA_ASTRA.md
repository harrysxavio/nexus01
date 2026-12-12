# NEXUS — Mandato maestro de recuperación y transferencia a RB10

**Fecha:** 2026-12-12. **Estado:** mandato de recuperación solicitado por el propietario, pendiente de ejecución y aceptación. **Ejecutor extraordinario:** RB11 con Astra. **Director permanente después de la transferencia:** RB10. **Proyecto:** Rune-Boy — Crónicas de la Hermandad.

Este documento consolida los dos encargos extensos de recuperación integral y sostenibilidad preparados para el propietario. Sustituye la cola de prompts generales anteriores de RB11, no las decisiones del propietario, los defectos registrados, el canon ni las restricciones de seguridad. Los estados históricos citados deben actualizarse consultando las fuentes reales al iniciar. No es evidencia de implementación.

## 1. Resultado de producto y autoridad

El propietario no acepta el Studio ni el MVP actuales. Quiere crear un videojuego de fantasía vivo para reloj, con personajes coherentes, misiones, NPC, habilidades, animaciones, combate y progresión, y utilizar Studio como interfaz habitual de trabajo. No quiere administrar archivos, hashes, aprobaciones técnicas, agentes o prompts extensos. Debe poder jugar, explorar contenido, aprobar, solicitar cambios, comparar correcciones y ver novedades. Su interlocutor principal será RB10; excepcionalmente activará un especialista escribiendo solamente «Avanza».

Astra es una intervención extraordinaria para solucionar causas raíz, no una dependencia permanente. Asume temporalmente arquitectura, recuperación técnica, integración, QA y coordinación. Puede cuestionar decisiones anteriores de RB10, refactorizar o sustituir componentes inadecuados mediante evidencia y escoger alternativas mejores. Preservar originales, canon, identidad de personajes aprobados, decisiones humanas, seguridad y posibilidad de rollback. No reconstruir por defecto, eliminar datos, inventar aprobaciones, ampliar irreversiblemente el alcance ni rediseñar maestros aprobados sin autorización. No cambiar servicios ajenos.

Primero auditar y fijar un plan ejecutable; luego ejecutar, probar, publicar y desplegar incrementos pequeños. No detenerse en un plan. No requerir autorización para decisiones técnicas reversibles dentro del alcance. Consultar al propietario para decisiones creativas fundamentales, canon, cambios irreversibles o ampliaciones materiales. No convertir una auditoría del histórico en un bloqueo para el juego.

## 2. Arranque y jerarquía de fuentes

Recuperar código y archivos reales, no trabajar solo con resúmenes:
- Repositorio harrysxavio/nexus01, AGENTS.md, skills, rama main, PR abiertos/fusionados, issues y comentarios NEXUS-STATUS.
- Rama studio-state, operational/studio-state.json y recibos asociados. SQLite productivo: eventos originales del propietario, decisiones y solicitudes. No publicar la DB cruda.
- Drive RuneBoy y espejo local autorizado, maestros, manifiestos, catálogos, archivos PNG/GIF/atlas, anclas y evidencias.
- RM09, contratos narrativos y de autonomía, progresión, combate, UX Watch-First, ART_BIBLE, CHARACTER_CREATION_STANDARD, CHARACTER_RIG_STANDARD, DELIVERY_PROTOCOL, estándar Studio y esquemas vigentes.
- Configuración efectiva de DON-SERVER, servicios, recursos, logs y pruebas de las builds.
- Issues #96, #98, #106, #118, #100–105, #123–126 y posteriores. Revisar PR #122, su despliegue y todo cambio posterior. En el corte previo #122 estaba abierto y reportado desplegado; verificar nuevamente, no asumir.
- Recuperar TODAS las solicitudes y aprobaciones originales y posteriores, incluidas notas/feedback. No pedir al propietario reconstruirlas.

Definir precedencia explícita: decisiones del propietario y canon autorizado; contratos normativos vigentes; plan y prioridades actuales; tareas operativas; guías y skills compatibles. Resolver conflictos de alcance sin inventar autorizaciones. Consolidar AGENTS.md como punto de entrada corto con enlaces a instrucciones vigentes por rol; retirar mandatos sustituidos de la superficie activa preservando histórico. No seguir acumulando apéndices contradictorios. Un único backlog, fuentes vigentes localizables y trazables. Registrar las decisiones arquitectónicas y razones, no duplicar documentos.

## 3. Modelo operativo y arquitectura sostenible

Conservar responsabilidades claras:
| Autoridad | Contenido |
|---|---|
| SQLite | Eventos originales, comentarios, decisiones exactas del propietario |
| GitHub main/PR | Código, reglas, contratos, skills, manifiestos, evidencias |
| GitHub Issues | Encargos, defectos, ACK, dependencias, resultados |
| studio-state | Proyección operativa versionada, recibos, build, estados y frescura |
| Drive | Maestros gráficos, entregas reales y derivados autorizados |
| DON-SERVER | Espejo verificado, ejecución, QA, Studio y despliegue |

Mantener identidad lógica estable del recurso, revisión inmutable y SHA exacto. Distinguir maestro, derivado, alias, QA, atlas, revisión y recurso principal. Unificar la proyección de estados y elegibilidad para todas las vistas. Separar publicación, recepción, QA dimensional/técnico, QA perceptual, aprobación artística y disponibilidad/integración. No heredar aprobación a bytes nuevos ni tratar una aprobación de QA como aceptación del arte final. Un recurso aprobado puede estar pendiente de integración: conservar ambas verdades. No declarar una entrega disponible por un merge o HTTP 200.

Mantener SQLite como autoridad de eventos humanos; publicación automática e idempotente a studio-state, con outbox persistente, reintentos, cursor, reconciliación, agrupación de incidencias y protección frente a interrupciones y concurrencia. Probar nuevas decisiones con DB aislada. Importar respuestas reales y enlaces a revisiones; no simular ACK ni confundir issue registrado con ejecución. Conservar comentarios exactos, historial y solicitudes duplicadas agrupadas por defecto. No cerrar una corrección que requiere aprobación humana hasta decisión exacta; distinguir cierre técnico de aceptación.

Medir límites efectivos de CPU, memoria, PIDs/hilos, red, gh y rclone antes de modificar recursos. Corregir timeouts y pthread_create mediante evidencia; no eliminar límites a ciegas. Serializar trabajos pesados o separar worker cuando corresponda, con colas, backoff, cache seguro y recursos acotados. Sincronización incremental por cambios reales; evitar copiar o procesar todo repetidamente. Generar derivados y miniaturas reutilizables, carga diferida, no cargar toda la colección en móvil. Publicar recibos completos coherentes con catálogo, versiones y archivos de Drive, no solo métricas agregadas desactualizadas. Mostrar último éxito y error breve al propietario; traza sanitizada solo en diagnóstico.

## 4. Studio — experiencia del propietario

Cuatro áreas principales: **Jugar, Revisar, Colección, Novedades**. Conservar la portada compacta lograda en #122 y completar el flujo, no volver a diseñar desde cero sin causa. Diseño móvil primero, coherente también en escritorio. Arte real, jerarquía visual, etiquetas en español, acciones evidentes, navegación corta, accesos únicos. Configuración y archivo técnico separados; ocultar SHA, rutas, PR, bytes, inventarios, logs, sync manual y formularios administrativos de las vistas normales. La sincronización manual es mecanismo excepcional, no rutina.

### Ficha única
Por defecto: imagen/GIF real, nombre, ID corto inequívoco que resuelve entidad+revisión exacta, vigencia, estado de decisión/corrección y acción contextual. No exigir al dueño seleccionar alcance, justificar, introducir SHA, evidencia ni estado local. Registrar esos campos automáticamente según contexto. Detalles avanzados cerrados por defecto. PNG: sin reproducción, cuadro siguiente, bucle ni mensajes GIF; zoom/fondo opcionales. GIF/clip: reproducible con controles reales cuando soportados. No apilar avisos. Todas las rutas deben usar los mismos componentes y reglas. Mostrar comparación anterior/nueva claramente, al mismo tamaño y en contexto Watch cuando proceda. Facilitar captura con ID corto.

### Colección
Secciones separadas sin filtros obligatorios: Raiders, NPC, bestias/enemigos, habilidades, animaciones, escenarios y equipamiento/objetos. Una ficha por identidad lógica; agrupar vistas, retratos, expresiones, poses, clips, equipo y relaciones. No contar maestro, exportación, miniatura, atlas, lámina QA y comparación como creaciones diferentes. Mostrar por defecto arte vigente aprobado y probado en Studio, diferenciando disponibilidad de juego. Conservar aprobaciones exactas antiguas aunque falte QA de integración; no volver a pedirlas. Candidatos reales revisables y correcciones en espacios separados, histórico/técnico accesible pero no en colección principal. No promover recursos rechazados/no probados. Reconciliar estados faltantes mediante evidencia, no inferir por filename.

### Libro de habilidades
Códice de videojuego: poderes del Guía, dones individuales y técnicas del Raider separados. Nombre, icono, animación reproducible, descripción breve, titular/compatibilidad, condiciones y disponibilidad real. Probar capacidades implementadas. Atlas, máscaras, parámetros y comparativas técnicas en detalles cerrados. Familias gráficas no equivalen a habilidades funcionales, asignadas o desbloqueadas. No inventar costes ni capacidades.

### Animaciones
Derivar de entregas normalizadas y revisiones vigentes, no limitar al manifiesto estático inicial. Agrupar por personaje/criatura, locomoción, actividad, combate, interacción y ambiente. Reproducción inmediata de clips reales; nueva revisión corregida y comparación con anterior, histórico separado. Resolver selección de revisión y estados en Animation Lab y demás vistas desde la misma fuente.

### Novedades
Orden de más reciente a más antiguo por fecha creativa o publicación verificable; distinguir fecha de recepción. Si no se conoce, indicarlo sin inventar. Miniatura/GIF real, nueva creación vs corrección vs mejora jugable. Agrupar auxiliares; no elevar recursos antiguos por recopia o sincronización. Acceso directo a ver/probar/revisar. Mostrar cambios desde última visita cuando sea viable.

### Revisión y feedback
Separar «Requiere mi decisión», «Correcciones listas», «Mis solicitudes» e histórico. El contador de Inicio, menú y centro debe aplicar exactamente la misma elegibilidad, sin duplicar recursos que pertenecen a una corrección lista. Bloqueos internos y QA pendiente no son decisiones del propietario. Corregir discrepancia observada: Inicio cero frente a centro seis por decidir. Las revisiones rechazadas salen de aprobación ordinaria; se presentan solo nuevas revisiones que superen sus gates. No volver a solicitar aprobaciones ya registradas. Mostrar estado humano: vigente/no vigente, aprobado, por aprobar, corrección solicitada, en corrección (ACK real), corrección recibida/lista según validación.

Un único comentario desde cualquier ficha, habilidad, animación, escena, misión o combate debe guardar contexto exacto disponible (ID, revisión, build, escena, acción, timestamp), confirmar recepción, publicar en GitHub, derivar al responsable y mostrar seguimiento. Distinguir nota informativa y solicitud accionable solo si es imprescindible; no perder observaciones. Reconciliar respuesta del agente y nueva revisión; no exigir que el dueño copie el encargo. Las pruebas escriben datos aislados, no decisiones ficticias productivas.

## 5. Dirección y coordinación permanente

| Rol | Responsabilidad |
|---|---|
| RB10 | Dirección, producto, prioridades, conflictos, auditoría y seguimiento |
| RB01 | Raiders, maestros, identidad, expresiones y poses |
| RB02 | Escenarios, anclas, profundidad, ambientes, iluminación |
| RB03 | Narrativa, NPC en contexto, quests, diálogos, continuidad |
| RB04 | Dones, técnicas, poderes, VFX, feedback y compatibilidad |
| RB05 | NPC, criaturas, enemigos, identidad y bestiario |
| RB06 | Arquitectura funcional, persistencia, lógica y aceptación |
| RB07 | UX Watch-First, combate, game feel, balance y playtesting |
| RB08 | Animaciones completas, movimiento, continuidad, QA temporal |
| RB11 | Único escritor runtime/Studio, integración, servidor, automatización, despliegue |

Crear/actualizar una skill operativa común y fichas de rol con fuentes y herramientas disponibles. Los especialistas consultan GitHub antes de producir, confirman recepción NEXUS-STATUS y coordinan dependencias por issues vinculados. Evitar asignar trabajos duplicados a sesiones concurrentes; definir titular, alcance, exclusión/lease o mecanismo equivalente según capacidades. Cada encargo: responsable, prioridad, defecto/objetivo, entradas reales, elementos protegidos, cambio autorizado, criterios de aceptación, salidas exactas, dependencias, ACK, evidencia, PR y revisión entregada. No repetir un diagnóstico como resultado material.

Utilizar ejecutores autorizados de DON-SERVER cuando haya capacidad real; no asumir que un chat de ChatGPT independiente puede ser activado desde el servidor ni que posee herramientas de arte, escritura Drive o ejecución. Si falta capacidad, registrar bloqueo específico y alternativa (activación mínima «Avanza», ejecutor diferente o herramienta autorizada); no simular comunicación ni solicitar continuamente prompts al propietario. No instalar servicios de pago ni infraestructura externa sin autorización.

### Protocolo AVANZA (obligatorio en toda disciplina)
Cuando el propietario diga «Avanza», «Continúa», «Sigue trabajando» o «Revisa tus pendientes»:
1. Leer AGENTS.md, instrucciones vigentes del rol, studio-state, issues y comentarios asignados; recuperar decisiones recientes, prioridades, dependencias y trabajo ya iniciado.
2. Cargar skills y archivos reales de referencia. Seleccionar tarea realizable de mayor prioridad y confirmar recepción real. Si está bloqueada, registrar motivo y escoger otra independiente autorizada.
3. Ejecutar trabajo material, validar, corregir defectos autónomamente y cambiar método si falla. No detenerse al primer rechazo ni repetir intentos sin progreso. Trabajar en lotes pequeños con checkpoints.
4. Publicar archivos reales en Drive según contrato y manifiestos/código/pruebas en GitHub mediante PR, con identidad, revisión, SHA, bytes, dimensiones, procedencia, QA y vínculo a solicitud. Comprobar lectura/existencia. Confirmar recepción y prueba en Studio; si depende de RB11, registrar pendiente exacto sin afirmar integración.
5. Actualizar estado, dependencias, lecciones preventivas y siguiente tarea; continuar si hay capacidad y alcance. Resumen breve: entregado, qué puede verse/probarse, siguiente y bloqueo real.

Mantener flujo de correcciones prioritario y flujo de nuevas creaciones autorizadas en paralelo, capacidad acotada, sin detener todo por una dependencia difícil. RB10 fija prioridades y resuelve conflictos, no redacta un prompt por cada PNG o clip. Las ideas nuevas del propietario se registran, evalúan compatibilidad/canon/impacto, clasifican MVP/mejora/expansión, asignan y preservan en backlog; no ampliar automáticamente alcance ni perderlas al cambiar de chat.

### Protocolo RB10 (dirección después de Astra)
Ante «¿Cómo vamos?», «¿Qué falta?» o «¿Cómo avanzamos?», leer estado operativo real y frescura; contrastar decisiones, solicitudes, issues, ACK, PR y merge, artefactos Drive, recibos, build desplegada y evidencia de experiencias. Distinguir planificado, asignado, ejecución confirmada, producido, publicado, recibido, validado, disponible, aprobado e integrado. Detectar estancamiento, discrepancias y dependencias. Registrar acciones correctivas y prioridades directamente en GitHub cuando se disponga de acceso; verificar sus efectos en sesiones posteriores. No afirmar acceso al servidor ni activación de chats externos sin evidencia. Informar al dueño solo cambios materiales, qué puede probar, decisiones necesarias y bloqueos. No medir creatividad por informes, archivos auxiliares o número de PR. Establecer instrucciones de dirección en skill/repositorio y procedimiento de transferencia.

## 6. Skills profesionales — investigación, selección, instalación y distribución

Investigar de forma amplia bibliotecas públicas y fuentes oficiales de gamedev y agent skills. Puntos de partida a verificar (no asumir vigencia, licencia o compatibilidad):
- https://github.com/openai/plugins/tree/main/plugins/game-studio
- https://github.com/abagames/agentic-gamedev-skills
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- https://github.com/xikhar/pixelcore
- https://github.com/qiuaoru-coder/game-design-agent-skills
- https://agentskills.io/specification

Ampliar investigación según huecos. Evaluar pertinencia, calidad, licencia/redistribución, seguridad de instrucciones/scripts, dependencias, compatibilidad con RM09 y Watch, capacidades de ejecución, resultados y utilidad para modelos básicos. No instalar indiscriminadamente colecciones completas, motores ajenos o dependencias pesadas. No ejecutar scripts remotos sin inspección. Adaptar métodos útiles respetando licencias y atribución; fijar versión/commit, revisar contenido y probar. Mantener original/procedencia identificable y mecanismo de actualización/rollback.

Cobertura mínima:
| Dominio | Capacidades |
|---|---|
| Dirección | Arquitectura, planificación, dependencias, auditoría, coordinación y producto |
| Arte | Pixel art, anatomía, identidad, expresiones, criaturas, dirección artística |
| Animación | Sprite-first, spritesheets, poses clave, locomoción, anticipación, contacto, recuperación |
| Escenarios | Level design, iluminación, anclas, profundidad, oclusión, ambientes |
| Narrativa | Diálogos ramificados, quests, continuidad, NPC y autonomía |
| Habilidades | Mecánicas, game feel, combate, VFX, partículas y balance |
| UX | UI de videojuegos, accesibilidad, Watch-First y pruebas perceptuales |
| Ingeniería | Máquinas de estados, persistencia, QA, optimización, CI/CD y rendimiento |
| Operación | Automatización, entrega, integración, comunicación y recuperación |

Consolidar y aprovechar las tres skills existentes rune-boy-character-rig, rune-boy-arcane-vfx, rune-boy-runemotion-director. Adoptar formato Agent Skills, preferiblemente .agents/skills/ con SKILL.md, referencias, scripts, plantillas, validadores, ejemplos buenos/rechazados, pruebas y dependencias. Crear registro de skills con origen, versión, licencia, adaptación, responsable, herramientas, alcance y resultado de validación. Instalar/habilitar las necesarias y compatibles en RB11; compartir en repo las que puedan redistribuirse. Para chats sin instalación local, lectura obligatoria desde GitHub y utilización de herramientas realmente disponibles. Probar por entorno; no afirmar que versionar equivale a instalar en todos los clientes. Matriz real de capacidades y adaptadores mínimos.

Cada tarea para modelo básico debe contar con instrucción localizada, referencias reales, ejemplo aprobado y rechazado (motivo), entradas y salidas, pasos, restricciones, validación automática y perceptual, publicación y definición de terminado. No exigir interpretación de historial completo. Prevenir defectos recurrentes actualizando skill/validador correspondiente, no creando documentación redundante. Reservar decisiones complejas a dirección/arquitectura. El objetivo es ejecución sostenible, no maximizar número de skills.

## 7. Fábrica creativa y Visual Lock universal

Aplicar a todos los Raiders, NPC, enemigos, criaturas, equipamientos, retratos, expresiones, poses y animaciones. Identidad aprobada se protege; personaje nuevo tiene libertad dentro de dirección artística. Recuperar maestros reales, múltiples vistas y referencias aprobadas antes de generar. Preservar cara, anatomía, proporciones, pelaje/escamas, cabello, rasgos, materiales, vestimenta, ornamentos, paleta, estilo y densidad de detalle. Permitir postura, expresión, movimiento, perspectiva, iluminación y oclusión naturales. No rediseñar sin autorización.

No confundir Visual Lock con congelar el rostro o cambiar pocos píxeles. Una emoción debe ser reconocible: ojos, mirada, párpados, cejas, boca, hocico, mejillas, cabeza y lenguaje corporal según especie. Una pose de combate debe comunicar intención, peso y apoyos. No llamar ataque a guardia, movimiento completo a deformación mínima ni animación a un PNG. Utilizar Sprite-First, poses completas guiadas, máscaras, composición, edición localizada, pixel editing o método híbrido apropiado. No repetir una técnica que mostró deriva; no prohibir una alternativa útil por fallos de otra implementación.

Ciclo: referencias verificadas → cambio y elementos protegidos → pose clave → comparación con maestro → QA perceptual independiente cuando sea posible → corrección razonada y cambio de método → gate de pose → secuencia → revisión de todos los frames y reproducción en contexto. Realizar inicialmente hasta tres ciclos correctivos razonados por pose si son viables, continuar con estrategia distinta solo si hay progreso verificable; si falta herramienta/acceso/capacidad, documentar causa y derivar. No regenerar sin fin ni mostrar experimentos evidentemente malos. Métricas de píxeles ayudan pero no sustituyen percepción. Validar identidad, intención emocional/corporal, naturalidad, peso, apoyo, continuidad, legibilidad en Watch, VFX/capas y trazabilidad. Solo candidatos suficientemente revisados llegan al propietario.

Correcciones prioritarias conocidas: #15–18 / issues #123–126, Ivar reconocimiento v002 e incertidumbre v004 rechazados: producir expresiones naturales distinguibles preservando neutral aprobado, no ajuste superficial de ojos. Guardia baja y prueba de combate de Tovan rechazadas por no parecer combate: pose y secuencia realmente combativas, maestro oficial. Consolidar todos los comentarios previos. Walk v015, rest v017 y meditate v017: validar y recibir las versiones existentes sin regenerar por defecto. Recuperar estado posterior real. Continuar producción de otros personajes, bestias, NPC, equipo, habilidades y ambientes autorizados; no quedar indefinidamente en Tovan/Ivar. Cada recurso tiene consumidor o lugar en backlog. Priorizar capacidades jugables y mantener nuevas creaciones en paralelo.

## 8. Contrato universal de recursos y migración

Consolidar perfiles normativos versionados verificables por máquina por rol y familia. Dimensiones, aspecto, formato, alpha, escala aparente, orientación, framing/landmarks, pivotes, anclas, iluminación, paleta, detalle, grid/atlas/timing, nombres, criterios y evidencia. Referencias existentes: pantalla y fondos Watch 410×502; retratos runtime 128×128, slot diálogo 112×112 como área de presentación (no obliga nueva exportación); Tovan celda 96×112 pivot (48,108); Hilandera referencia 224×192; Centinela referencia 160×256. Consolidar perfiles de criaturas y resolver 80×96 históricos. Mantener dimensiones originales de maestros; no estirar ni forzar todas las especies a igual anatomía/altura. Todas las expresiones compatibles mantienen encuadre, escala facial y formato de exportación. Ocho orientaciones según estándar de turnarounds vigente, reflejos únicamente validados.

Auditar inventario completo por rol real, dimensiones efectivas de imagen/celda, tamaño, SHA, contrato, anclas, alpha, clipping, relaciones, identidad y prueba. PASS/FAIL/NOT_VERIFIED/NA con causa; no marcar tamaños distintos como defectos automáticamente. QA dimensional no equivale a Visual Lock ni aprobación. Resolver pendientes por clase priorizando recursos usados; histórico no bloquea gameplay. Agrupar duplicados por identidad/revisión/rol/hash, no borrar originales. Corregir defectos confirmados; publicar nueva revisión al cambiar bytes o contrato. Cambios importantes de estándar: análisis de impacto, regenerar derivados afectados como lote coherente, actualizar consumidores, manifiestos, anclas, atlas y previews, probar y permitir rollback. No heredar aprobación de arte cambiado. Automatizar gate de futuras recepciones, bloquear promoción no conforme, mantener candidatos explícitos. Publicar detalle auditable y cobertura, no solo porcentajes.

## 9. MVP — juego real y Watch-First

No desarrollar un laboratorio de botones ni una aplicación de texto con imágenes estáticas. Mantener RM09 como motor único salvo refactor justificado y compatible. Raider autónomo con personalidad; Guía sugiere, observa e interviene mediante poderes autorizados. Diferenciar don individual, técnica aprendida y poder del Guía. Conservar canon, reglas de resolución, consentimiento, persistencia previa a presentación y consecuencias reales. Consumir recursos existentes antes de generar otros.

- **Santuario:** vida autónoma, descanso, lectura, meditación, estudio, transiciones naturales, objetivos comprensibles, ambiente y anclas correctas. Reducir controles permanentes. No convertir rutinas en granja de progreso.
- **Posada A01:** NPC visibles e identificables, retratos, expresiones naturales, gestos/ambiente cuando corresponda, lluvia/fuego, conversaciones paginadas, decisiones claras, consecuencias y recuerdos persistidos. Mantener consentimiento independiente de Maela/Ivar, privacidad de cartas, ambos desenlaces, iniciar/continuar/repetir/recuperar. No esconder todo el escenario con texto.
- **Exploración:** desplazamientos, transiciones, escala, perspectiva y anclas coherentes; descubrimientos y decisiones significativos, no bloques de texto por cada paso.
- **Combate:** acceso directo y repetición desde estados iniciales equivalentes, además del recorrido. Amenaza visible, anticipación, decisión autónoma del Raider, intervención opcional del Guía, movimiento corporal, habilidad, contacto/defensa/esquiva según hechos, consecuencia visible y recuperación. Probar O, sugerencias y G01 cuando elegible; mostrar diferencias reales, reserva/costes y persistencia según contrato. No inventar daño, victoria, aprendizaje ni desbloqueos. HOLD sin daño/temporizador automático, TECH_CHECKPOINT no victoria. A20.S04 es pulso de laboratorio, no combate completo. Completar clips materiales de Tovan/Hilandera y posteriormente otros enemigos autorizados; no reutilizar H02/K2 rechazados ni presentar guardia como ataque. Avanzar tras gates del slice hacia Jugable-01 con desarrollo y dos desenlaces reales conforme narrativa vigente.
- **Progresión:** mostrar hechos, recuerdos, conocimiento, vínculos y aprendizaje auténtico condicionado a hitos. Personalidad, dominio de don/técnica, sabiduría y legado según reglas; no XP universal, niveles genéricos, puntuación moral o recompensas de rutina. No forzar magia en cada interacción. D06 y otras capacidades solo si se cumplen sus gates; no inventar compatibilidad.
- **Watch-First:** 410×502 nativo y tamaño físico calibrable. Validar texto por área real, sin recortes, overflow ni desplazamiento innecesario. Priorizar escena visible y controles claros; referencia margen 24 px, separación 12 px, hitboxes 88×88 o superiores según casos. Paginación natural, pocas pulsaciones, contraste, legibilidad, interlocutor, reacción. Separar diagnóstico de juego. Medir fluidez y respuesta, no afirmar QA física por simulador.

No iniciar sonido ni firmware hasta aceptación del MVP web y autorización de la puerta física. Preservar hardware y servicios existentes. No abrir otra campaña o motor paralelo.

## 10. Plan de ejecución — prioridades y puertas

Preparar un backlog único en GitHub, con IDs, responsable, dependencia, entregable, aceptación y siguiente acción. No limitarse a escribirlo. Reutilizar #96, #98, #106, #118 y demás issues en vez de duplicar. Actualizar prioridades según auditoría real.

| Fase | Entrega y condición de salida |
|---|---|
| 0 Auditoría | Mapa de causas raíz, fuentes vigentes, contratos/skills contradictorios, capacidades reales y plan priorizado; comenzar correcciones concretas |
| 1 Studio + coordinación (P0) | Flujo simple de propietario, estados únicos, recepción y feedback completos, correcciones existentes reconciliadas, estabilidad y evidencias de versión |
| 2 Producción (P1, paralela) | Skills seleccionadas/instaladas/portables, perfiles y validadores, tareas AVANZA, recursos corregidos y nuevas creaciones probadas |
| 3 MVP (P2, paralelo) | A01 viva y rejugable, Santuario mejorado, combate convincente con alternativas y G01 real, progreso permitido, pruebas y despliegue por incremento |
| 4 Primera aventura (P3) | Jugable-01 con inicio, desarrollo, conflicto, descubrimiento, aprendizaje si procede y desenlace según contratos |
| 5 Watch/sonido | Fuera de ejecución actual; puerta del propietario tras aceptar MVP web |
| Transferencia | RB10 y disciplinas operan sin Astra mediante contratos, skills, pruebas y backlog |

No exigir finalizar la clasificación de todos los recursos históricos para publicar una mejora jugable. No seguir ampliando Studio indefinidamente. Trabajar en paralelo donde dependencias lo permitan. Priorizar cierres pequeños que el propietario pueda utilizar.

## 11. Pruebas, rendimiento y definición de terminado

Medir baseline y objetivos verificables razonables para hardware real: apertura Inicio/colección, apertura/reproducción de recurso, tiempo comentario→GitHub, entrega→recepción, CPU/RAM/hilos, concurrencia, errores, latencia de interacción, FPS y estabilidad. Registrar medición antes/después, metodología, build y límites. No inventar cifras ni declarar rendimiento sin prueba.

Pruebas de navegador móvil 390×844 y 360×800, escritorio, carga lenta/error, recarga, navegación directa, no duplicación, consistencia de contadores, PNG/GIF, aprobaciones heredadas exactas, solicitudes, correcciones comparables, persistencia, fallo/reintento sin duplicados, sincronización, accesos y privacidad. Juego nativo 410×502, hitboxes, texto, clips y efectos reales, ambas salidas A01, alternativas equivalentes en A20, recuperación/idempotencia, consecuencias y reservas verdaderas. Inspección perceptual independiente cuando disponible; fixtures y pruebas unitarias no sustituyen casos reales. Aislar pruebas que escriben eventos y conservar backups/rollback.

Una tarea solo se declara terminada para el alcance probado cuando existen artefactos reales, manifiesto/identidad/SHA, QA técnico y perceptual aplicable, recepción, visualización/reproducción, prueba funcional cuando corresponde, estado operativo actualizado, evidencia accesible y aprobación del propietario si es necesaria. Diferenciar pendiente, parcial y no verificado. Publicar capturas/GIF/video reales de la build desplegada en ubicación accesible a RB10; no usar maquetas, rutas privadas inaccesibles o meros conteos como prueba. Verificar build exacta, commit de fuentes, recibos e inventario; no heredar QA de build anterior.

## 12. Demostración de independencia de Astra y entrega de dirección

Probar con sesiones nuevas y modelos de menor capacidad disponibles, utilizando repo, skills, referencias y encargo, no historial de chat:
A. «Avanza» → recuperación de tarea → ACK → producción material → QA → publicación.
B. Comentario desde Studio → issue → responsable real → nueva revisión validada → comparación y decisión.
C. Entrega Drive → recepción automática → agrupación correcta en Studio.
D. RB10 consulta estado real → detecta discrepancias → prioriza y deriva sin historial.
E. Cambio jugable → pruebas funcionales/perceptuales → disponible en Studio.
F. Idea nueva del propietario → backlog sin perder contexto ni alterar alcance indebidamente.
G. Interrupción de comunicación → recuperación sin duplicados ni pérdida de aprobaciones.

Si un entorno no permite ejecutar una prueba, declarar NOT_VERIFIED, bloqueo y alternativa; no certificar independencia por tener documentos. Comprobar que skills y métodos son recuperables y utilizables en cada entorno. Si falta activación automática de chats, probar activación mínima «Avanza». No prometer ejecución continua de chats externos.

Entregar formalmente a RB10: arquitectura objetivo y ADR necesarios, mapa de responsabilidades y capacidades, AGENTS.md consolidado, skill de dirección y protocolo AVANZA, skills compartidas/instaladas/probadas con registro de licencias/versiones, contratos de recursos y pruebas, backlog ejecutable, estado de correcciones/MVP, procedimiento de recepción e integración/despliegue, evidencias accesibles, limitaciones y mantenimiento futuro. Publicar el plan vigente con enlaces desde el punto de entrada, actualizar studio-state y dejar un resumen ejecutivo de qué se puede jugar/revisar. RB10 retoma dirección normal; RB11 ejecución; custodios mantienen responsabilidad artística y funcional. No declarar recuperación terminada por redactar el plan; iniciar y completar incrementos materiales hasta donde permitan capacidades autorizadas, registrar pendientes concretos y transferir sin dependencia permanente de Astra.

## 13. Restricciones de operación

- Preservar DON-SERVER, Don, Ovis, Herdr, Tailscale, seguridad, credenciales y servicios ajenos. RB11 mantiene Drive remoto de solo lectura autorizado; custodios publican arte con sus accesos legítimos.
- No publicar secretos, datos personales ajenos, DB cruda, configuración sensible, rutas privadas ni credenciales. No exponer servidor, contratar servicios ni instalar infraestructura pesada sin autorización.
- No auto-merge de código ni escritura simultánea sobre runtime; PR de cambios para merge del propietario. Actualizaciones operativas autorizadas en studio-state sin PR de cada evento.
- No sobrescribir/borrar arte aprobado ni fingir estados, aprobaciones, QA o comunicación. Conservar maestros e histórico.
- Sin sonido ni firmware todavía. No ampliar alcance sin criterios de producto.
- Éxito: propietario juega, explora, aprueba y comenta desde Studio; RB10 dirige con evidencia; «Avanza» basta para que cada disciplina trabaje; creaciones coherentes y juego progresivamente más completo. Menos intervención, no más burocracia.
