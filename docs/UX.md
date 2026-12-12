# UX vigente v0.3 — propuesta

Mantener 410×502, área teórica 33×40.5 mm. 88×88 px mínimos (~7 mm), preferir 100–120, separación 12, margen 24, revisar esquinas. Texto 24–28, títulos 30–36, reloj 72–84. Una o dos decisiones visibles y tres zonas de navegación (88×88) cuando proceda. Cabecera informativa, no interactiva. Marco mágico fino fuera de hitboxes. No hacer botones pequeños de don o arma.

Raíz no circular: Círculo ← Santuario → Aventura → Herramientas. Swipe izquierda avanza, derecha retrocede; arriba desde Santuario abre Raider, abajo panel rápido. Flechas y botón Inicio equivalentes; acceso a Raider/panel también mediante páginas secundarias visibles. Dentro de módulo, horizontal cambia páginas, vertical desplaza texto/lista; no interceptar scroll. Umbrales iniciales 55/70 px y eje 1.3. Nunca ejecutar una decisión por gesto; bloquear navegación durante confirmación/grabación salvo salida explícita. No usar tiempos de reacción.

| Vista | Contenido y acción |
|---|---|
| Santuario | Hora, Raider animado pequeño, estado del círculo; continuar historia |
| Selección | Elegir una raza por página, luego una casta por página; ficha del protagonista fijo sin spoilers, confirmación, don asignado, arma una por página, prólogo |
| Aventura | Escena viva, intención del Raider, observar |
| Decisión | Narración breve, 1–2 influencias por página, opción de habilidad cuando aplicable |
| Encuentro | Escena animada, estrategia, una decisión de clímax; sin barra de ataque repetitivo |
| Resultado | Acción animada saltables, consecuencia narrada, continuar |
| Raider | Retrato, nombre, rasgo, estado; páginas de don, arma, recuerdos |
| Círculo | Miembros paginados/lista, estado real, invitar, misión conjunta |
| Campamento | Descanso, interacción ambiental, recuerdos |
| Oráculo | Estado de modo narrativo opcional; selección clásico/IA, no identidad dentro de historia obligatoria |
| Herramientas | Reloj, Pomodoro e ideas, ajustes |
| Memorias | Grabación, detener, guardar/descartar, biblioteca, IA opt-in |
| Panel rápido | Wi-Fi, brillo, audio, reducir movimiento |

Sincronización no equivale a presencia. Etiquetar fallos y pendientes. No mostrar consejos morales como notificaciones obligatorias. Mantener voz de interfaz separada del mundo; los Raiders no saben de los Guías.

Adenda v0.6: selector paginado de raza y casta aprobado, nueve protagonistas fijos. Botón grande confirmar; no selector de apariencia ni cambios de personaje posteriores. El códice puede mostrar los nueve linajes sin revelar pasados completos.

## Adenda v0.7
Raza → casta → tres preguntas de ficción (una por pantalla, opciones paginadas) → revelar identidad/nombre → forja con estado pendiente/validado → arma → prólogo. Alternativa texto para habilidad solo si implementada con consentimiento; no pedir datos personales. Sin reroll. Si falta red, mostrar don pendiente o preforjado IA (según decisión); herramientas siguen. Ver IDENTITY_V07.

## Adenda v0.8
Tres preguntas sobre Guía con aviso breve de finalidad; opciones grandes paginadas. Si forja falla ofrecer Pre-forjado IA / Esperar; explicar diferencia y permanencia antes de confirmar. Herramientas disponibles. Mostrar estado don Disponible / En recuperación / No aplicable (candidato). Colores de efectos no únicos indicadores de estado.

## Adenda v0.10
Modo escena (arte dominante), lectura (arte reducido y texto), decisión (contexto y botones grandes), crónica consultable. Paginación provisional 20–35 palabras cuando espacio lo permita; corte natural y retomar. Menú de refugio ofrece continuar historia, explorar o descansar/conversar; rutas y riesgos visibles. Validar en hardware.

## Adenda v0.11
Perfil del Raider: identidad, evolución cualitativa, don y arma en páginas separadas; crónica y recuerdos; inventario paginado por categorías. No mostrar score de agencia ni moral numérica. Mostrar riesgos y disponibilidad antes de acción. Parámetros candidatos.

Adenda v0.12: ficha necesidades e intuiciones, objetivo y ruta autónomos, códice de poderes separado de inventario (solo equipo, provisiones, objetos de historia). Encuentro por pulsos con amenaza/intención, estrategia o poder, resolución animada; dos acciones por página, sin QTE. Raider ambiental en reloj/Pomodoro/ideas; guardar batalla al salir, no penalizar herramientas. Ver COMPANION_V012.


## Adenda Watch-First v0.13 — candidato (RB07, 2026-12-11)
Contrato implementable: [design/ux/watch-first-v001.json](../design/ux/watch-first-v001.json). Base 76e73339cd94e897e6b22419c06cc4078a29fe2a, PR #70–72 fusionados. Este candidato actualiza presentación, no reglas, canon, cámara, anclas ni arquitectura. Para A01/A20 prevalece tras aceptación RB10; conservar CONTEXTO v004 y perfiles activos. RB11 único implementador; RB03 autoriza textos/hechos, RB06 conserva Store, RB01/RB05/RB08 autorizan retratos/poses; RB04 binding G01. No segundo portal, ni firmware.
**Hallazgos de fuente**: app.js L68–69 intro A20 hardcode incluye Edris/Fen excluidos por selección RB03; divide por párrafos, no por fit. L78–80 A20 hasta A/B/O/G01 + confirmar simultáneos, resultado etiquetado, HOLD técnico. CSS .mvp-actions button min-height42, font-size10/9 móvil; .mvp-story 12px, .mvp-scene-action 44px. L152–155 A01 una línea fuente por página sin medición, 3 opciones + confirmación S01, S02 A/B envían directamente; texto 13–15px, botones 38/42px, overlays de revisión/pasos/dimensiones. A01 retratos no se usan en partida; #72 solo aprobó maestros exactos Maela/Ivar, export/runtime separados. #64/#69/#72 reportan pruebas funcionales; no constituyen prueba de legibilidad física. No cambiar ambos desenlaces ni G01 para corregir UI.
**Objetivo físico:** fabricante Waveshare 2.06in 410×502; cálculo diagonal 52.324mm, píxel 0.080728mm, área nominal 33.098×40.525mm. Texto 30px≈2.42mm de em (altura de glifo menor), control88px≈7.10mm, margen24≈1.94mm, gap12≈0.97mm. Texto 28–32, line38 a 30, botones 88–110, min88×88, separación12, márgenes24. Nunca reducir tipografía para meter texto; repaginar con fuente real. Cabecera informativa v004 y=12..46 es única excepción no interactiva; arte puede sangrar. No overlay encima de siluetas; en E/G CTA superior evita pies existentes.
**Handoff RB11:** implementar siete plantillas declaradas (exploración, lectura, conversación, decisión narrativa, decisión de combate, acción/habilidad/resultado, descubrimiento/aprendizaje). Consumir geometría JSON, no redibujar maestros. Para A01 usar retrato aceptado por hash en turno, fallback texto; S01 P/E/O paginado, S02 selección/confirmación, 03A/03B/END desde evento. A20 lectura literal autorizada, mismo C y cues A/B/O/G01; mostrar consecuencias elegibles y fin de prueba. Clue/memory solo hecho nuevo confirmado; aprendizaje únicamente si contrato autoriza cambio real, no añadir XP ni skill. Modos fit/nativo/calibrado en simulador actual, regla externa 30mm y ajuste manual. Diagnóstico fuera de stage. Pruebas WF01–07 del JSON, mantener suite existente. Solicitar evidencia de build real a 410×502 y prueba calibrada; no certificar pantalla física sin prueba real.
**QA del contrato**: 9/9 controles aritméticos PASS, incluyen rectángulos, hitboxes, gaps, protección C y envolvente E/G. DOM, tipografía, paginado real, retratos, timing, lectura y tacto físico NOT_VERIFIED hasta RB11. No mockups gráficos ni binarios nuevos; esta entrega son coordenadas y contrato consumibles, no build desplegada.
