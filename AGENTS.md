# Instrucciones para agentes

ESTADO: PREPRODUCCIÓN v0.12. No implementar firmware, backend, IA ni servicios hasta aprobación explícita del dueño. Se permiten documentación, storyboard, arte de referencia y prototipo visual no productivo. Leer docs/INDEX_V03.md, VISION_V03.md, DECISIONS.md y todos los documentos vigentes. Si existe conflicto, VISION_V03 y decisiones explícitas del dueño prevalecen. DESIGN_V02, design/screens y prototype/index.html son históricos.

No convertir Guía en avatar ni Raider en personaje controlado directamente; no editor, no dos miembros hardcodeados, no taps intensivos ni recompensas obligatorias por productividad. Mantener coherencia narrativa, motor determinista separado de IA, UX 410×502, objetivos táctiles grandes, modo clásico local, privacidad y arquitectura modular. No asumir pines, versiones BSP o rendimiento. No almacenar secretos ni recursos sin derechos. Comentar código, pruebas, registrar decisiones, usar feature/* y PR en implementación. No iniciar agentes de implementación antes de G0–G2 aprobados; G3 es validación física autorizada posteriormente.

Dirección B (pixel art detallado) aprobada; no asumir hoja modelo definitiva. Wi-Fi esencial, BLE opcional. Leer HARDWARE_CONNECTIVITY.md y PERSONALITY_ENGINE.md: fórmulas, presupuestos y hosting son candidatos. No tratar IA como autoridad de personalidad ni usar clics como evidencia. No implementar hasta aprobación explícita.

Razas confirmadas Dracónico, Oso, Liebre; 3 castas cada una, polar erudito/panda chamánico/rojo guerrero. Leer RAIDERS.md y CASTE_ART_V05.md. No usar Varkin/Sylren/Korvath como protagonistas vigentes. Opción C aprobada: nueve arquetipos, elegir raza y casta, instancias diferenciadas v0.7; no editor. Tres bases de movimiento, no nueve rigs. Leer CHARACTERS_V06 y ANIMATION_REUSE_V06. No incorporar datos privados de los Guías ni perfilar jugadores. Arcos y nuevos nombres candidatos; no aprobar implícitamente. Catálogo JSON es candidato. Casta inicial influye, no determina moral ni restringe armas.

Leer IDENTITY_V07, DON_FORGE_V07 y STORAGE_VARIANTS_V07; prevalecen sobre personaje fijo/don aleatorio. Tres preguntas sobre preferencias autodeclaradas del Guía, azar persistente, nombre variable, don solo IA con whitelist y validación; no usar datos privados ni perfilar al Guía. Forja C aprobada: online personalizada o preforjada IA/esperar; no inventar proveedor ni compatibilidad SD. No desarrollar hasta aprobación.

Leer MYTHOLOGY_V08.md y MAGIC_V08.md como propuestas para revisión, no canon aprobado. Preguntas transparentes, sin diagnóstico ni uso de datos privados; colores/arma/efectos aprobados como concepto. No sustituir don confirmado al reconectar.

Leer ATLAS_V09, NARRATIVE_STYLE_V09 y PILOT_V09. Tres razas jugables; demás pueblos solo NPC. Mapa por nodos, no simulación mundo abierto. Separar mapa de autor/secretos de vista inicial. Tono hermoso y épico, sin moralejas obligatorias. Piloto en papel pendiente validación. No implementar sin aprobación.

Leer NARRATIVE_V010, VOICE_V010 y PILOT_V010; prevalecen sobre muestras anteriores. Voz de instancia, prosa original, fantasía épica accesible, libertad mediante storylets y consecuencias persistentes. No copiar autores ni mostrar etiquetas de motor, no generar acciones o efectos no validados. Validar lectura física y rúbrica antes de ampliar campaña; no implementar aún.

Leer RULES_V011 y PROGRESSION_V011; baseline candidato, no parámetros aprobados. No ejecutar IA como autoridad ni modificar estado por texto. Usar vectores de referencia cuando se autorice implementación; no iniciar firmware/backend aún.

Leer DUAL_AGENCY_V012, ENCOUNTERS_V012, GUIDE_CODEX_V012 y COMPANION_V012; prevalecen sobre combate/don/inventario anteriores. Raider autónomo, Guía con poderes directos acotados e intuiciones, ayuda externa consentida. Inventario solo equipo/provisiones/historia; no crafting ni XP productividad, no deterioro por ausencia. Parámetros candidatos, sin implementación.

## Dirección artística v0.13
Leer docs/ART_BIBLE_V013.md y usar design/v013/tovan_anchor.png como ancla visual. No cambiar estilo arbitrariamente. Mantener coherencia de personajes, regiones, UI; revisar en tamaño 410×502. Arte piloto no equivale a firmware ni autorización de implementación.

## Protocolo de entrega visual
Toda entrega de arte se publica por disciplina en design/README.md; mantener originales, exportaciones, metadatos y previews. No afirmar publicado sin verificar rutas. No usar chat como única fuente. No producir variantes innecesarias; seguir ASSET_CATALOG.md y ART_BIBLE_V013.md. Los assets locales v0.13 pendientes no son archivos publicados. Sin firmware hasta aprobación.

## Entregas gráficas con limitación de transferencia
Aplicar design/DELIVERY_PROTOCOL.md. Cuando no sea posible subir binarios, entregar ZIP organizado con rutas relativas y hashes; actualizar documentación y estado en GitHub, distinguir local de publicado, usar previews en chat solo según necesidad. No asumir que el usuario ya importó el ZIP.

## Actualización 2026-11-30 — almacenamiento gráfico en Drive
El propietario confirma Google Drive (carpeta RuneBoy compartida en chat) como almacén de transferencia de binarios. Se subieron los 17 archivos originales v0.13 individualmente bajo sus rutas exactas design/... y el ZIP organizado en la raíz. Listado de Drive verifica 17/17 nombres, ubicaciones y tamaños, sin duplicados de este lote; SHA-256 remoto no comprobado. Se crearon las 12 carpetas por disciplina. El manifiesto conserva estado GitHub separado: transferencia a Drive no equivale a commit de binarios. Los identificadores de carpeta privada no se publican en el repositorio público. En cada lote futuro, guardar fuentes, exportaciones y previews en Drive con rutas idénticas, actualizar manifiestos/documentación GitHub y verificar subida. No cambiar estado artístico ni de hardware por esta transferencia.

## Corrección artística v0.14
Consultar docs/ART_REVISION_V014.md. Guardar todo recurso creado en Drive en rutas equivalentes al repo; verificar escritura y actualizar manifiesto GitHub en cada entrega, preservar solo versiones válidas. No confundir fuentes con sprites normalizados ni declarar animación validada sin GIF y QA.

## Política de aprobación artística
Base activa Tovan v0.14. Conservar proporciones anatómicas y escala fija, no reescalar cada pose por altura total. Comparar al mismo tamaño antes de entrega. Retirar de Drive y árbol activo los recursos rechazados y sus referencias. No mantener copias de rechazo en las carpetas del proyecto; no reescribir historial Git sin instrucción específica. 

## Puerta obligatoria de coherencia visual
Antes de publicar cualquier lote de personajes, comparar cada pose y cuadro con la base aceptada en la misma escala de render (sin ajustar altura por postura), con una línea de apoyo común cuando corresponda. Revisar cabeza y rostro (silueta, ojos, orejas, pelo), proporciones de torso, brazos, manos, piernas y pies, vestuario, ornamentos, colores y continuidad de movimiento. Considerar perspectiva y escorzo. Registrar medidas comparables y distinguir estimaciones de mediciones; una celda de dimensiones correctas no demuestra anatomía consistente. Preferir reutilizar capas maestras y rigs; una aprobación estética de fuente no sustituye QA de exportación. Si hay diferencias de identidad, corregir antes de publicar; no conservar pruebas rechazadas en carpetas activas. Aplicar a todos los Raiders, NPC y enemigos sin excepciones. No aprobar por defecto ni declarar validación física sin prueba.

## Puerta obligatoria de coherencia narrativa — RB03
Antes de escribir, revisar, ampliar o adaptar aventuras, guiones, diálogos, storylets o prompts narrativos, leer [estándar rector de autoría narrativa](docs/adventures/RB03/ESTANDAR_NARRATIVO.md), [biblioteca RB03](docs/adventures/RB03/README.md), docs/NARRATIVE_V010.md, docs/VOICE_V010.md y reglas/canon vigentes. La sección 9 del estándar recoge los requisitos permanentes del propietario: fantasía original de calidad literaria, inmersión, voces diferenciadas, variedad de experiencias, ramas completas con texto y consecuencias, continuidad, memoria, agencia Raider/Guía invisible, modo clásico completo y accesibilidad. Aplicar plantilla y puerta de calidad; si no cumple, corregir antes de incorporar. Documentar y verificar cada entrega Markdown en GitHub; Drive solo si aporta valor o se necesita transferencia. La expansión de guiones está autorizada por el propietario; la validación de hardware, firmware, backend e integración IA NO lo están. No interpretar la lectura física pendiente como bloqueo para autoría de papel. No declarar aprobación de canon ni QA física inexistente.

## Skill obligatoria de rig y animación de personajes
Antes de producir o revisar personajes animados, leer [.agents/skills/rune-boy-character-rig/SKILL.md](.agents/skills/rune-boy-character-rig/SKILL.md) y [docs/CHARACTER_RIG_STANDARD.md](docs/CHARACTER_RIG_STANDARD.md). Aplicar a Raiders, NPC, enemigos y criaturas; el propietario no debe reiterar consistencia. Usar el arte maestro aprobado y rig/piezas reutilizables donde sean adecuados, pero no forzar un rig de recortes para todos los movimientos: para movimiento primario que cambie silueta, apoyo, perspectiva u oclusión (por ejemplo caminar, sentarse o levantarse), crear poses completas coherentes con el maestro; reservar el rig de recortes para movimiento secundario de rango corto cuando las articulaciones permanezcan cubiertas. El método actualizado y sus límites están en CHARACTER_RIG_STANDARD.md v0.20. El piloto v0.19 no autoriza producción de clips fallidos ni firmware. QA geométrico y visual obligatorio antes de publicar; conservar solo arte válido en carpetas activas.

## Skill obligatoria de poderes y efectos — RB04
Antes de crear, revisar o asignar habilidades, dones, técnicas o VFX, leer [.agents/skills/rune-boy-arcane-vfx/SKILL.md](.agents/skills/rune-boy-arcane-vfx/SKILL.md) y [registro RB04](design/effects/README.md). Aplicar sus reglas y checklist, usar G01 v002 como ancla de dirección artística aprobada, producir tandas de 1–2 con ficha, atlas, GIF, integración día/noche, QA y mapping. Registrar cada corrección para no repetirla. No confundir aprobación visual, asignación, balance y validación en placa. GitHub oficial para reglas; Drive para binarios individuales. No iniciar firmware.

## Control obligatorio de continuidad narrativa RB03
Antes de redactar o publicar cada lote, consultar [CONTINUIDAD_NARRATIVA.md](docs/adventures/RB03/CONTINUIDAD_NARRATIVA.md) y [estándar rector vigente](docs/adventures/RB03/ESTANDAR_NARRATIVO.md), secciones 9–10. Cotejar mapa/grafo, catálogo de localizaciones, historia, ambiente y clima, versión de reglas, identidad de personajes, presencia y hechos anteriores. Documentar cambios propuestos y comprobar referencias; no inventar ruta, origen, poder, recuerdo o canon. Respetar norma día/noche RB02. Actualizar matriz por lote y verificar publicación. QA de papel no equivale a QA de motor ni hardware.

## Crecimiento literario de los Raiders
Aplicar [estándar narrativo vigente](docs/adventures/RB03/ESTANDAR_NARRATIVO.md), sección 11, y [biblioteca de arcos](docs/adventures/RB03/arcos/README.md). Historias ricas, con crecimiento orgánico mediante experiencias y diálogos, sin sermones ni abrumar. No evaluar ni manipular al Guía, no imponer moraleja o puntuación moral, no modificar personalidad por texto. Respetar identidad persistida, variantes de origen, canon, clima, mapa y recuerdos reales. Validar el arco de muestra antes de multiplicar campañas. No iniciar implementación ni declarar QA física inexistente.

## Segunda pasada literaria obligatoria RB03
Consultar ESTANDAR_NARRATIVO vigente, sección 12 (v005). El propietario solicita elevar la calidad narrativa: manuscrito autónomo, atmósfera funcional, tensión y subtexto, voz individual y evolución mediante acciones, sin sermones ni saturación. Revisar prosa visible antes de publicar y después validar continuidad y ramas. No confundir prosa con metadatos. Aplicar gradualmente a guiones anteriores sin alterar hechos ni IDs aprobados. No declarar revisión exhaustiva, canon o hardware aprobado por una publicación.

## Puerta de creación de personajes RB01
Antes de generar o modificar arte de personajes, leer [CHARACTER_CREATION_STANDARD.md](docs/CHARACTER_CREATION_STANDARD.md), biblia y skill rune-boy-character-rig. Aplicar comparativa contra fuentes Ursak aceptadas, identidad cultural y formato limpio de giro; cinco vistas reales mínimas, completar cobertura de ocho vistas por dibujo o reflejo validado según simetría. No presentar candidatos con deriva ni afirmar rig listo por concepto. Guardar aprobados en Drive por rutas y actualizar GitHub con estados y QA. Ver [catálogo Ursak](design/characters/ursak/README.md).

## Limpieza activa de recursos RB01
Aplicar design/characters/ursak/ACTIVE_ASSETS.md. Mantener una sola hoja maestra oficial por personaje; no reintroducir turnarounds sustituidos ni paquetes obsoletos. Las hojas vigentes Ursak tienen ocho orientaciones. Preservar únicamente fuentes necesarias, clips vigentes y dependencias técnicas verificadas; no borrar rig en uso sin reemplazo reproducible. Distinguir arte aprobado de QA técnica. El paquete v0.13 está retirado, no ejecutar su importación.

## Entrada de Rig Lab
Leer [RIG_LAB_HANDOFF.md](design/characters/RIG_LAB_HANDOFF.md) antes de construir o modificar rigs y clips. Resolver fuentes vigentes, comprobar dependencias y presentar GIF por movimiento antes de publicar como recurso válido.

## Narrativa de acción RB03 — v006
Consultar ESTANDAR_NARRATIVO §13 y Volumen IV. Mantener aventura literaria, mayor acción e interactividad: amenaza visible, objetivo, intervención opcional del Guía, resolución del Raider autónomo y motor, guardar, animar, narrar. No exigir reacción rápida ni cambiar ENCOUNTERS_V012. Escribir combate, victoria, derrota, rescate, retirada y reanudación según estado. No inventar mapas, poderes, recursos ni efectos. No imponer moralización. La matriz SAGA_MEMORIA_CAMINOS_V001 es documento de autor; no revelar secretos por asociación ni requerir todos los arquetipos.

## Orden de trabajo RB07 — combate (2026-12-08)
Antes de producir o integrar clips de combate, consultar [RB07-RIG-001](design/characters/RB07_RIG_REQUIREMENTS_V001.md). El propietario autoriza continuar preproducción visual RB07. Priorizar cobertura reutilizable P0 Tovan + Hilandera Negra dentro del backlog RB07; inventariar fuentes y vistas reales, aplicar poses clave, GIF y QA obligatorios. Registrar bloqueos, anclas por cuadro y sincronización RB04; no inferir aprobación individual de clips, firmware ni hardware. Mantener enlace en RIG_LAB_HANDOFF.


## RB10 — Dirección general RuneMotion (2026-12-08)
El propietario encomienda dirección y convergencia a RB10. Antes de producir en cualquier RB, leer [plan M0.1](docs/RB10_RUNEMOTION_M01.md) y [skill RuneMotion Director](.agents/skills/rune-boy-runemotion-director/SKILL.md). Congelar expansión horizontal; trabajar solo en backlog RM vigente, reutilizar y detenerse al completar el entregable. Las autorizaciones anteriores de expansión editorial/artística se acotan al slice activo; no se borra contenido. Mantener estándares vigentes y puertas ROADMAP, sin firmware/backend/IA hasta autorización explícita. RB10 dirige prioridades; RB07 combate; RB08 — Animation Lab (nuevo chat, RM-08) produce clips; RB06 integración. Rig Lab es una metodología histórica, no otro chat. Aplicar la revisión 002 del plan M0.1 y su orden de trabajo. No considerar A20 completa por validar S04. Reportar evidencia y bloqueos, no inventar aprobación ni QA.

## RB11 — Nexus Integration Lab (DON-SERVER)
Por mandato del propietario, RB11 ejecuta materialmente recuperación, QA, procesos reproducibles e integración acotada. Leer [orden Ola 4 RB11](docs/RB10_RUNEMOTION_M01_OLA4_RB11.md) antes de ejecutar. RB10 dirige; disciplinas conservan custodia y aprobación técnica; propietario aprueba arte y futuras puertas. RB11 no sustituye criterios artísticos/funcionales, no modifica main ni fusiona PR, no publica binarios masivamente. Drive RuneBoy solo lectura tras confirmación de rotación/reautorización OAuth; no acceder a otros directorios. No alterar servicios Don, seguridad, discos, credenciales ni infraestructura. Sin firmware/compilación/placa/backend/IA hasta autorización explícita. Reusar herramientas, entregar evidencia material, no duplicar trabajo. RB03/RB04 en reserva, L2/L3 bloqueados.


### NEXUS Studio (autorización del propietario, 2026-12-09)
RB11 puede mantener el portal privado NEXUS Studio en DON-SERVER, únicamente como herramienta de visualización, revisión y adaptador del RM09 ya existente. No es backend de juego ni autoridad de reglas. Servicio user-systemd solo loopback y recursos privados; toda ruta Tailscale Serve es un cambio de red independiente sujeto a autorización específica. No fusionar PR automáticamente ni publicar binarios privados. Ver `docs/NEXUS_STUDIO_PORTAL.md`.


### RB10 — NEXUS Studio oficial (2026-12-09)
El propietario confirmó acceso privado desde su PC. Aplicar [estándar de operación y entrega v001](docs/RB10_NEXUS_STUDIO_STANDARD_V001.md) y [esquema de intercambio](design/studio/delivery-schema-v001.json). RB11 mantiene el portal existente e indexa recursos reales de GitHub/Drive RuneBoy; custodios confirman semántica y RB10/propietario decisiones. No duplicar manifiestos históricos, no aprobar por hash ni por importación, no regenerar recursos. Eventos humanos por recurso/revisión/hash, exportación sanitizada por PR; no cambios automáticos de fuentes. H01 gate fuente/máscara #36/#37 habilitado para candidato, H02 v005 aún bloqueada; L1 P0, catálogo P1 paralelo, L2/L3/firmware/placa congelados. No crear otro portal ni cambiar red/servicios Don.


### Mandato RB10 — MVP y Jugable-01
Leer [orden de convergencia](docs/RB10_MVP_JUGABLE_01.md), que reemplaza prioridades anteriores dentro del slice delimitado. MVP de capacidades, después primera aventura completa compartible, luego expansiones. No más inventarios generales ni trabajo creativo fuera del camino crítico. RB11 único escritor runtime/Studio; catálogo existente se conserva ocultando ruido por defecto. No declarar H02/L1 aprobados ni iniciar firmware físico sin gate del propietario. Mantener canon, pruebas, seguridad y servicios Don.
