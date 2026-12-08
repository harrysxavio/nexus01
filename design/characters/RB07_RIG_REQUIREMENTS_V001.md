# RB07-RIG-001 — Orden de trabajo Rig Lab
2026-12-08. Propietario autoriza continuar preproducción visual RB07 y solicita documentar requerimientos Rig Lab. No implica aprobación de clips futuros, cambio de canon, parámetros de motor, firmware ni pruebas físicas. P0/P1/P2 son prioridades dentro de RB07; coordinar con cola Rig Lab. Diseño híbrido en PR #3 (aún no fusionado al consultar); esta orden no depende de ese PR.
## Fuentes y situación
Leer AGENTS, CHARACTER_CREATION_STANDARD, CHARACTER_RIG_STANDARD (v0.20 y puerta de poses/carrera), skill rune-boy-character-rig, RIG_LAB_HANDOFF, ART_BIBLE, UX, ENCOUNTERS_V012, DUAL_AGENCY_V012, RB-A20-reina-hilos-negros, RB05 inventario v002, RB04_V025, pilot-bindings-v026 y registros vigentes.
Tovan: maestro design/characters/ursak/bambu/tovan/reference/tovan-turnaround-360.png, base sprites/base-v014.png 96x112 RGBA pivote (48,108), escala 2x; idle/walk pilotos, rig v019 piloto no final. Nueve maestros Raiders aprobados. Hilandera RB05-055: design/enemies/hilandera-negra-turnaround-360.png, Fen/Edris aprobados visualmente según RB05 v002, rigs pendientes. RB04 v030: 21 familias con dirección aprobada, 0 bindings reales validados. RB02 índice no confirma cueva A20; no sustituir por Cripta. Binarios no inspeccionados aquí: búsqueda Drive no concluyente. Rig Lab debe confirmar archivos, hashes locales, dependencias y fuente activa antes de generar.
## 1. Intake y poses clave (P0)
Inventario por actor/movimiento/vista: REUTILIZABLE / ADAPTAR / FALTANTE / BLOQUEADO; fuente, versión, hash, QA, motivo. No rehacer clips aceptados ni reintroducir v013. Comparar maestros y bases a escala fija; resolver discrepancias. Tovan: posterior/3-4 espalda (Ojo), frontal/3-4 (Eco), lateral/3-4 conjunto (Contexto). Hilandera: frontal/3-4 hacia Raider, lateral/3-4 conjunto; dorsal solo si necesaria. Ocho vistas maestras no implican ocho direcciones animadas. No espejar asimetrías sin revisión. Entregar primero 2–3 poses clave por actor para composición y después GIF; no fijar escala de araña sin cotejar maestro y encuadre.
## 2. Backlog (IDs de demanda, no clips existentes)
| ID | Prioridad | Actor | Familia / orientación inicial | Aceptación |
|---|---|---|---|---|
| T01 | P0 | Tovan | combat_idle, posterior/frontal 3-4 | pies estables, respiración secundaria |
| T02 | P0 | Tovan | guard_enter/guard, conjunto/frontal | postura estable |
| T03 | P0 | Tovan | evade_step, conjunto/lateral | cobertura S04, transferencia de peso |
| T04 | P0 | Tovan | defend, frontal/3-4 | defensa compatible, sin arma obligatoria |
| T05 | P0 | Tovan | hit_react, frontal/3-4 | impacto real, no fingir daño en evasión |
| T06 | P0 | Tovan | recover, conjunto | postura y posición real |
| H01 | P0 | Hilandera | combat_idle, frontal/3-4 | ocho patas anatómicas, apoyos reales |
| H02 | P0 | Hilandera | threat_raise, frontal/3-4 | anticipación mantenible sin temporizador ni golpe |
| H03 | P0 | Hilandera | lunge, conjunto/frontal | preparación, impulso, contacto |
| H04 | P0 | Hilandera | ground_impact, conjunto | contacto suelo, polvo externo; reutilizar H03 si suficiente |
| H05 | P0 | Hilandera | recover, conjunto | apoyo final, reutilizar H03 si natural |
| T07 | P1 | Tovan | attack/counter, lateral/3-4 | arma/técnica válida |
| T08 | P1 | Tovan | cast/channel, frontal/3-4 | ancla de emisor; don propio, no gesto obligatorio para Guía |
| T09 | P1 | Tovan | run/retreat, lateral/3-4 | puerta de carrera P01–P08; reutilizar si pasa |
| T10 | P1 | Tovan | exhausted/victory_react | solo estado real |
| H06 | P1 | Hilandera | turn/reposition | S05–S07 |
| H07 | P1 | Hilandera | web_action | S05; ancla hilo, efecto independiente |
| H08 | P1 | Hilandera | hit_react/stagger | S06; no confundir tambaleo con muerte |
| H09 | P1 | Hilandera | block/retreat | S07/S08; expulsión viva |
| H10 | P1 | Hilandera | defeated | S09A solo confirmada |
| N01 | P1 | Fen | idle/listen, relocate, reaction | rescate condicional |
| N02 | P1 | Edris | idle/talk/react | entrada/exterior confirmado |
| X01 | P2 | Otros Raiders/criaturas | biblioteca por anatomía | tres bases de movimiento, nueve identidades; no duplicar sets por arma |
P0 = 11 familias, no 11 clips nuevos obligatorios. Orden: poses, T01/H01/H02, T03/H03/H04, T02/T04/T05/T06/H05. Probar una rama de evasión S04 antes de ampliar; P1 resto de pulsos, no bloquea piloto. Fen solo si confirmado, no necesario en P0. No inventar daño, don, arma o resultado. No fabricar ataque moviendo idle. No ilustración exclusiva por ataque.
## 3. Contrato de exportación
Poses completas guiadas por maestro para cambios de silueta, apoyo, perspectiva u oclusión; recortes únicamente secundarios de rango corto con solapes. No forzar rig bípedo a araña; ocho patas anatómicas (no necesariamente todas visibles). Preparar hoja de poses con extremidad, peso, contacto y oclusión antes de interpolar. Exportación offline PNG RGBA alfa real; celda/rects, escala nativa fija, sin suavizado. Tovan 96x112 (48,108) cuando aplique; ampliar lienzo documentando pivote si acción lo requiere, sin deformar cuerpo. Hilandera celda/pivote según medidas. Armas, objetos, sombra, fondos y VFX separados.
Metadatos: actor_id, clip_id, revision, source_path/source_sha256, view (ángulo anatómico y dirección pantalla), sheet_path/sheet_sha256, cell/rects, frame_durations_ms, loop/transition, ground_pivot, render_scale, socket_positions_per_frame, contact_events_ms, layer_order/masks, visual_approval, QA, dependencies, preview_410x502, review_gif. Coordenadas locales px desde esquina superior izquierda, x derecha, y abajo. Anclas aplicables: ground, body_center, hand_l/r, weapon_grip/tip, emitter, impact, threat_front_legs, web_origin/target (solo validado), shadow. Ausente = null y motivo; no inventar puntos. Declarar root_motion por cuadro o in_place; compositor separa desplazamiento mundo/cámara para no duplicarlo. Contactos visuales en ms no infligen daño/coste.
RB04 v025/v026: sincronizar cue con socket y contacto real; G01 candidato de barrera anclado al suelo del receptor, no requiere gesto de Tovan; R01 solo arma y corte compatibles, no asignar automáticamente a A20. Capa atrás/frente/máscaras según cue validado. Animación después de resolución persistida; orden soporte, acción Raider, amenaza, consecuencias; omisión y fallback pose válida/texto; duración candidata 1–3 s, no recortar sin revisar.
## 4. Aceptación
- Verificar fuente/hash, landmarks a escala fija, anatomía, cara, vestimenta y asimetrías. Bloquear familia si falta fuente o pose clave.
- QA a velocidad real y cuadro a cuadro: manos/patas sin duplicados, contactos, continuidad de silueta, alfa, recorte, duración, costuras, loop/fin. Verificar 96x112 cuando corresponda y composición 410x502 sin suavizado. No presentar GIF fallido. PASS/FAIL/NOT_VERIFIED por control, evidencia y cuadros; pendientes obligatorios bloquean aprobación.
- GIF real por movimiento, preview 410x502 (Ojo/Eco/Contexto según vista), lámina de poses y comparación maestro. Tras aprobación visual individual: atlas, JSON, GIF, fuente reproducible, hashes, QA. Drive rutas espejo y GitHub documentación; verificar ruta, nombre, tamaño y hash local; remoto separado. No publicar rechazos activos. Usar DELIVERY_PROTOCOL si falla transferencia. 
- Estado separado por familia: inventario, poses, GIF QA, aprobación visual, exportación, transferencia, binding RB04, integración RB07/RB06, hardware. No declarar hardware validado sin placa. Tovan en árbol activo existente; Hilandera conserva maestro único design/enemies/hilandera-negra-turnaround-360.png; acordar subcarpeta de clips con RB05 sin duplicar maestro.
## 5. Dependencias y devolución
RB02 cámara, columna, corredor, repisa, anclas, acceso/retorno; fondo neutro explícito si falta, no habilitar aventura real. RB04 cue y anclas verificadas. RB05 confirmar maestro/escala e IDs; RB06 solo integrar después de QA y puertas ROADMAP con autorización aplicable. RB07 compone seis pantallas y demo P0. Devolver matriz de cobertura, rutas/hashes, lámina, GIF, preview, QA, bloqueos y siguiente lote; actualizar registro enlazado. No ejecuta otro chat automáticamente. Esta orden no certifica clips ni cambia prioridades ajenas sin coordinar.
