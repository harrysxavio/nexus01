---
name: rune-boy-arcane-vfx
description: Procedimiento obligatorio para crear, revisar, exportar y registrar poderes, dones, técnicas y efectos visuales de Rune-Boy (RB04).
---
# Rune-Boy — dirección y producción arcana
## 1. Leer antes de producir
Leer AGENTS.md, design/effects/README.md, design/effects/RB04_V002.md, docs/ART_BIBLE_V013.md, docs/CHARACTER_RIG_STANDARD.md, docs/GUIDE_CODEX_V012.md, docs/MAGIC_V08.md, docs/DON_FORGE_V07.md, docs/DUAL_AGENCY_V012.md, design/maps/README.md y docs/adventures/RB03/ESTANDAR_NARRATIVO.md. Verificar versiones activas y decisiones explícitas. No inventar canon ni asignaciones. Tomar G01 v002 (Drive RuneBoy/design/effects/v002/G01/) como ancla aprobada de dirección artística por el propietario; no como validación técnica en placa.
## 2. Reglas no negociables
- Calidad antes que cantidad: 1–2 poderes por iteración; no publicar recursos inferiores para cumplir volumen.
- Fantasía épica original, magia antigua, belleza, potencia y elegancia; materiales, filigrana, iluminación y partículas intencionales. No círculos RPG genéricos, estética arcade, saturación neón, UI futurista ni destellos agresivos. Los vestigios de máquinas son misterio mítico, no explicar su origen al Raider.
- Diferenciar las siluetas y movimiento según función: protección envuelve; restauración asciende y reanima; revelación descubre; ataque direcciona; anclaje se arraiga. Color no es único diferenciador. G01 no es plantilla de geometría para todos.
- Diseñar anticipación, desarrollo, clímax, resolución y disipación. No saltos de escala, posición o perspectiva entre cuadros. Mantener centro, pivote, profundidad y contactos. Reusar capas y geometría maestra; no redibujar el Raider. El Guía es invisible; no control directo del Raider.
- Integrar arte con RB01, RB02, RB03, conservar escala real, rostro visible, lectura del escenario y luz día/noche. No convertir la demostración en canon o asignación.
## 3. Flujo
1. Fijar ID estable, primitiva mecánica y contexto; describir lore, emoción, objetivo, límites y alternativas. Separar skill_id, effect_id, cue_id, reglas y asignación; usar Códice o lista de primitivas autorizada. Costes/magnitudes candidatos; no IA ejecutable ni nuevas reglas arbitrarias.
2. Escribir storyboard cuadro a cuadro; preparar fuente visual. Generar hoja de celdas iguales con márgenes suficientes, sin texto, personaje, fondo ni marcos. Preferir diseño maestro con transformaciones coherentes; descartar hojas inválidas.
3. Exportar PNG RGBA independiente y GIF individual; documentar ancho, alto, filas, columnas, orden, duración, pivote, capas, anclaje, evento, movimiento reducido. Primer y último cuadro vacíos si efecto transitorio. No forzar G01 160×160 o 18 cuadros a todas las familias; justificar cambios.
4. Probar a 410×502 con sprite vigente sin redibujarlo, fondos oficiales día y noche, misma escala/pivote; PNG y GIF de contexto. Revisar continuidad, brillo, recorte, transparencia, compresión GIF, sentido narrativo y legibilidad. Medir memoria decodificada y mantener runtime bajo demanda; no afirmar FPS/QA física sin placa.
5. Guardar ficha Markdown, manifest JSON, fuente, atlas PNG, GIF aislado, PNG/GIF día/noche, QA y scripts en Drive por versión e ID. Actualizar registro maestro en GitHub y CSV/JSON de Drive, links relativos y estado de transferencia. Verificar nombres y tamaños, hashes si accesibles. No publicar identificadores privados.
6. Solo después de QA estructural y visual, entregar candidato para revisión. Aprobación del dueño es independiente de QA en placa, balance y asignación. No continuar por volumen. Si falla, corregir o no publicar. No usar propuestas rechazadas como anclas.
## 4. Checklist de salida (PASS/FAIL/PENDIENTE + evidencia)
- Canon y agencia; identidad narrativa y función legible; estilo comparable a G01; diferencia funcional; no ocultar rostro ni efecto genérico.
- Continuidad de cuadros, anclaje, márgenes, orden y dimensiones; alfa real; GIF coincide con atlas; tiempo y pivote medidos; vista día/noche a 410×502; estado de movimiento reducido.
- Ficha completa, IDs y mapping sin asignación arbitraria; archivos individuales y fuente; verificación Drive/GitHub; decisiones y pendientes registrados.
- Si hay FAIL artístico/técnico corregir antes de publicar; si una prueba requiere placa, declarar pendiente y limitar alcance. No iniciar firmware/backend.
## 5. Aprendizajes permanentes
v001: 13 efectos demasiado básicos; no referencia artística. v002 G01: aprobado como dirección por el propietario; filigrana dorada, materialidad, progresión, integración y transparencia; contraste diurno sigue siendo aspecto a vigilar. Una generación de R01 produjo infografía en vez de atlas: nunca confundir concepto con exportación. Una prueba de contexto no equivale a asignación. Revisar esta sección y añadir cada corrección aprobada antes de cerrar una iteración. No hacer repetir al propietario las mismas observaciones.

### v003–v004
G02 v003 Hilo de Vida: dirección artística aprobada por propietario; hebras ascendentes, flor de luz y composición por capas para conservar rostro. G01 y G02 son referencias, no plantillas de silueta. G03 candidato: REVEAL se ancla a objetivo marcado, nunca revela secretos sin autorización de escena; separar demostración de escena canónica. Comparar luminosidad diurna/nocturna, usar atlas independiente con alfa y GIF sobre fondo neutro cuando la transparencia graduada no pueda representarse fielmente. No confundir aprobación estética con validación física.

### v005
G03 v004 Ojo del Vestigio aprobado artísticamente por propietario: iris de azul mineral y oro, anclaje al objetivo. G04 candidato: SPIRIT_ASSIST usa corriente direccional no avatar; revisar secuencia completa en hoja de contacto y suavizar extremos del ornamento persistente. Exportar GIF de movimiento reducido cuando viable. G01, G02 y G03 son referencias aprobadas de calidad, no geometría universal. No confundir QA de fotogramas con revisión física.

### v006
G04 v005 Eco del Destino aprobado artísticamente por propietario: corriente horizontal plateada, violeta y oro. G05 candidato: DISTRACT anclado a punto separado, fisura y fragmentos de luz lunar; no repetir aro basal. Atenuar bruma, conservar lectura del escenario, evitar interpretar grieta como portal o control de voluntad. Mantener G01–G04 como referencias aprobadas, no moldes de geometría. Registrar variante reducida y hoja de contacto.

### v007
G05 v006 Ruptura del Velo aprobado artísticamente por propietario: fisura y fragmentos de luz lunar, sin portal funcional. G06 candidato: LINK distingue dos extremos, punto medio y transferencia autorizada, sin duplicación ni avatar; motivos dracónicos y árbol son metáforas, no raza ni emblema canónico. Registrar offsets, escala y distancia visual; validar GIF y manifest con tiempos en múltiplos de 10 ms. No simular segundo participante ni consentimiento. G01–G05 son referencias aprobadas. Mantener variedad visual y pruebas día/noche, hoja de contacto y movimiento reducido.

### v008
G06 v007 Juramento de la Hermandad aprobado artísticamente por propietario: corrientes complementarias y emblema temporal simbólico, no invocación ni restricción racial. G07 candidato: ANCHOR debe transmitir peso y firmeza con punto de apoyo fijo, no crear colisiones ni reparación permanente. Preservar materiales oscuros mediante limpieza de alfa, no por luminancia sola; copiar celdas RGBA al atlas y comparar con cuadros exportados. Medir duración en los tres GIF principales. G01–G06 referencias aprobadas. Para técnicas Raider, separar acción física, arma, don único, anclaje y consecuencia autorizada; no inventar asignaciones ni redibujar personaje.

### v009
G07 v008 Ancla del Umbral aprobado artísticamente; siete referencias de Guía aprobadas. R01 candidato: técnica física/elemental, corte direccional sin sello del Guía; separar skill, don, arma, clip, anclaje y evento de resolución. No declarar sincronización con rig por montaje estático. Verificar canal alfa real; si fuente RGB contiene ajedrez, preferir regeneración RGBA o reconstruir mate con método documentado, revisar núcleos claros y contornos sobre ambos fondos, rechazar si hay residuos visibles. No incorporar infografías como atlas ni asignaciones/estadísticas implícitas. Registrar pérdidas posibles, orientación y sincronización pendientes.

### v010
R01 v009 Garra de Brasa aprobado artísticamente por propietario. R02 candidato: proyección elemental con origen fijo, expansión y volumen, diferenciada del corte; evitar recorte recto del extremo distal mediante margen y atenuación de alfa. Mantener escala común, alfa nativa y anclaje candidato separado de rig real. Emisor compatible con clip, no fijar raza, arma ni daño/área por geometría. G01–G07 y R01 referencias aprobadas; sincronización real, orientación y placa pendientes.

### v011
R02 v010 Aliento de la Montaña aprobado artísticamente por propietario. R03 candidato: control vegetal con corteza, tensión y línea de suelo común, no repetir HEAL; contraste contra follaje diurno, no inferir colisión o inmovilización de geometría. Conservar materiales oscuros, alfa nativa, escala y pivote. G01–G07 y R01–R02 referencias aprobadas. No asignar raza ni casta; sincronización con lanzamiento, balance y placa pendientes.

### v012
R03 v011 Raíces del Juramento aprobado artísticamente. R04 candidato: impacto físico con masa, aceleración y contacto fijo; no sello ni daño deducido de geometría. Revisar disipación final sin saltos, polvo sobre fondo diurno y sincronización con clip de contacto real. Mantener deuda de hoja de contacto y movimiento reducido G01–G03 explícita hasta completarla.

### v013
R04 v012 Golpe del Coloso aprobado artísticamente. R05 candidato: movilidad con estela baja detrás del actor, origen móvil, suelo constante y trayectoria autorizada; no proyectil ni teletransporte. Distinguir traslación de prueba con sprite estático de carrera sincronizada. Invertir pivote y offset junto al sprite cuando se valide orientación contraria. No imponer alcance o velocidad por demostración. Conservar deuda G01–G03, comprobar rutas relativas del mapping y no asignar raza/casta por nombre.

### v014
R05 v013 Paso de la Liebre aprobado artísticamente. R06 candidato: crecimiento angular de cristales, escarcha y disipación, no recolor de otro efecto ni congelación/colisión inferida. Corregir línea basal por fila sin cambiar escala por cuadro; revisar contornos y bruma en ambos fondos. Deuda G01–G03 completada con seis complementos derivados de atlas originales verificados por SHA-256, sin modificar arte aprobado; QA_SUPPLEMENTS.json y script en Drive v014. Registro maestro incluye rutas de contacto y movimiento reducido. Set fundador 13 rediseñados, 12 aprobados artísticamente. Antes de ampliar, preparar mapping de compatibilidad sin asignar definitivamente ni confundir don único, técnica aprendida y poder del Guía.

### v015 — compatibilidad
R06 v014 Velo de Escarcha aprobado artísticamente por propietario; 13/13 direcciones artísticas aprobadas. Leer design/effects/RB04_V015.md y compatibility-v015.json antes de proponer asignación o nuevos efectos. Prioridades culturales P y acceso potencial A no son desbloqueos, exclusiones, bonificaciones ni pruebas de rig. Separar técnicas Raider, don único IA y poderes del Guía. Validar oportunidades mediante escena/fase/affordance exacta y alternativa ordinaria; no inventar resultados. VFX candidatos del don requieren adaptación de lenguaje visual y whitelist aprobada, no equivalencia de reglas por apariencia. Cinco primitivas del don sin cue específico; priorizar por necesidad narrativa después de revisar mapping. No ampliar por volumen. No iniciar implementación.

### v016 — familias visuales del don
D01 Susurro del Bosque candidato para CALM_CREATURE; familia visual separada del don único, no don fijo ni nueva técnica. Abrir oportunidad de diálogo autorizada sin control mental ni equivalencia con DISTRACT/HEAL. Conservar arco abierto, hojas y luz tranquila, no envolver al objetivo como jaula. No simular criatura sin sprite aprobado; declarar demostración estática. Leer gift-cues-v016.json junto a compatibility-v015.json; distinguir cue candidato, aprobación de arte y whitelist de ejecución. Mantener cuatro brechas específicas y tres adaptaciones por revisar; no asignar ni ampliar por volumen.

### v017
D01 v016 Susurro del Bosque aprobado artísticamente. D02 candidato FIND_ROUTE: estrellas y filamentos sobre el suelo, no movimiento/teletransporte ni apertura de ruta. Proyección fija solo banco de arte; alinear con trayectorias realmente autorizadas por escena y grafo, comprobar obstáculos y orientación. Conservar perspectiva uniforme y legibilidad día/noche. Leer gift-cues-v017.json, quedan tres brechas específicas; no asignar don ni aprobar whitelist por arte.

### Corrección posterior a v017 — escala AMOLED y revisión D02
Propietario rechaza Sendero de las Estrellas y la composición regenerada. D02 v017 no debe utilizarse en el árbol activo de producción. No regenerar personaje ni fondo en demostraciones: componer desde sprite oficial y fondo oficial, 410×502 exactos. Diferenciar tamaño de celda de tamaño de render: Tovan base-v014 96×112, pivote (48,108); propuesta 2× (192×224, píxeles visibles 116×208), pendiente validación conjunta RB01/RB02/RB06. Escalado entero sin suavizado y pivote proporcional; revisar perspectiva, espacio de UI y contactos, no asumir escala definitiva universal. D02 rediseño candidato Brújula Astral, manifestación compacta de orientación de ruta válida, sin crear objeto de inventario; prueba estática 120×120, no atlas ni animación aprobados. No publicar recurso nuevo como activo antes de revisión del dueño.

### v018 — corrección de D02
D02 v017 rechazado explícitamente: no reutilizar cinta de estrellas ni bruma abstracta como solución activa. Nueva propuesta v018: tres balizas efímeras de piedra/bronce con núcleo estelar, materialidad y perspectiva, encendido secuencial; no crear objetos, inventario ni colisión. El usuario no indicó una causa precisa del rechazo: la hipótesis artística de mejorar silueta/dirección no constituye una preferencia confirmada universal. Mantener D02/VFX_D02, FIND_ROUTE y nombre de familia. Brújula Astral conceptual no aprobada. Componer con activos oficiales; 2× entero candidato y comparación 1×, no aprobar escala por esta prueba. No importar v017 ni declarar v018 aprobada antes de revisión.

### v021 — sincronización y cierre de segunda biblioteca
D02 v018 aprobado (v017 rechazado); D03 v019 fuente aprobada, exportación no revisada explícitamente; D04 v020 aprobado artísticamente; D05 v021 candidato SIGNAL_ALLY: estandarte alado efímero, no emblema de facción ni invocación de actor. Distinguir señal visual de recepción confirmada y del poder LINK; validar aliado, consentimiento y pista autorizada. Mantener alternativa local; no simular compañero. Recuperados los paquetes D03/D04 con hashes de manifiesto coincidentes localmente. Usar registro v021 y gift-cues-v021.json; 18 familias representadas, 17 aprobaciones artísticas, sin whitelist ni asignaciones definitivas. Las tres adaptaciones REVEAL_CLUE, STABILIZE_OBJECT y PROTECT_ALLY siguen pendientes. No iniciar firmware ni ampliar por volumen.

### v022
D05 v021 Llamado del Horizonte aprobado artísticamente por continuidad. D06 candidato REVEAL_CLUE: revelar marcas existentes con iluminación dorada de geometría fija, no iris del Guía ni memoria D03. Separar objeto de demostración del atlas de iluminación; alinear al objetivo real y marca autorizada, no inventar objeto, traducción o ruta. Revisar D06 sobre superficies y luces reales. Usar registro v022 y gift-cues-v022.json; 19 familias, 18 aprobaciones artísticas; D03 fuente aprobada, exportación pendiente de revisión explícita. D07 y D08 pendientes; no aprobar whitelist ni iniciar firmware.

### v023
D06 v022 Mirada del Erudito aprobado explícitamente. D07 candidato STABILIZE_OBJECT: celosía mineral abierta con cuatro nodos y filamentos tensados, no reparación ni barrera. Mantener objeto de muestra separado, alinear puntos de apoyo a objetivo real y no inferir colisiones. Validar contraste, oclusión y perspectiva; conservar autonomía y alternativa ordinaria. Registro v023: 20 familias, 19 direcciones artísticas aprobadas (D03 fuente aprobada, exportación pendiente de revisión explícita); D08 pendiente. No aprobar whitelist ni iniciar firmware.

### v024
D07 v023 Nexo de la Materia aprobado explícitamente. D08 candidato PROTECT_ALLY: manto abierto de pliegues azul y oro, capa detrás del destinatario con pivote de suelo; no barrera física, inmunidad, equipo ni curación. No simular emisor remoto ni otro jugador. Celda 256×256 para cobertura de escala 2× candidata; 256 KiB RGBA/cuadro, optimización y placa pendientes. Registro v024: 21 familias desarrolladas, 20 aprobaciones artísticas (D03 fuente aprobada, exportación pendiente explícita); ocho primitivas del don con cue específico candidato. D08 requiere revisión; no ampliar por volumen, validar escenas y rigs antes de implementación.

### v025 — integración gráfica
D08 v024 aprobado artísticamente; 21/21 direcciones, D03 fuente aprobada y exportación pendiente explícita. Antes de integrar leer RB04_V025.md y matriz normalizada v025 en Drive. Separar pivote de celda, anclaje lógico, socket de clip y evento de resolución. No inventar clímax faltantes ni ejecutar rig en ESP32; usar poses completas para movimientos primarios según CHARACTER_RIG_STANDARD v0.20 y recortes secundarios cuando compatibles. Las capas/anchors candidatos requieren clip y escena autorizados; resultado persistido antes de reproducir cue, omitir/asset ausente no repite lógica. Conservar originales, carga bajo demanda y comparar memoria/latencia en placa cuando autorizada. Piloto G01/R01/D08 candidato, 0 bindings, whitelist o hardware validados. No ampliar catálogo ni iniciar firmware por esta aprobación.
