# RM-04 — RB01 · Tovan: inventario e intake M0.1
Fecha: 2026-12-08. Responsable RB01. Estado: **en revisión (inventario y evidencia independientes entregados); poses P0 bloqueadas por reconciliación RM-02/RM-07 y QA geométrica**. No es certificación de rig, clips, ni hardware.

## 1. Alcance y fuentes
Plan rector consultado en main, revisión `91e2783f7dfd86345e77c8af684594a3246e91cb`: [RB10_RUNEMOTION_M01](../../docs/RB10_RUNEMOTION_M01.md), RM-04 y ola 1. Consultados AGENTS, skills rune-boy-runemotion-director y rune-boy-character-rig, [RB07-RIG-001](RB07_RIG_REQUIREMENTS_V001.md), [A20](../../docs/adventures/RB03/RB-A20-reina-hilos-negros.md) S03–S04, [estándar de creación](../../docs/CHARACTER_CREATION_STANDARD.md), [estándar rig v0.20](../../docs/CHARACTER_RIG_STANDARD.md), [handoff](RIG_LAB_HANDOFF.md), [inventario activo](ursak/ACTIVE_ASSETS.md), [maestros Ursak](../asset-manifest-ursak-turnarounds.json), [retratos](../asset-manifest-raider-portraits.json), [Tovan](ursak/bambu/tovan/README.md) y sus manifiestos/QA v014/v016/v017. PR #3 de storyboard abierto al consultar; no se presupone fusionado. No se localizaron informes RM-02/RM-07 separados en el árbol de main consultado; reconciliar con RB10, no asumir inexistencia en otras ramas.

RM-04 custodia identidad, fuentes, escala y poses/vistas necesarias para Tovan. RB08 produce GIF/atlas; RB07 dirige planos y demanda; RB03 confirma ramas/resultado; RB02 provee anclas/cobertura. No producir animación, nuevos Raiders, expresiones adicionales ni poses definitivas fuera de demanda reconciliada. Mantener nueve maestros y retratos aprobados; la lámina emocional de Tovan en revisión queda congelada, no publicada como aprobada. No borrar recursos válidos. No firmware/backend/IA/placa.

## 2. Inventario real
Prefijo B = `design/characters/ursak/bambu/tovan/` (Drive espejo). Listados actuales verificados por nombre, carpeta y tamaño. Se recuperaron bytes reales de Drive de los siete primeros archivos de la tabla y se calcularon SHA-256 localmente; coinciden tamaños con el listado. No equivale a comparación con un checksum remoto independiente. ZIP v019 comprobado localmente contra el hash histórico del README y tamaño remoto, no se redescargó. No publicar IDs privados.

| Recurso relativo a B | bytes | SHA-256 local / alcance |
|---|---:|---|
| reference/tovan-turnaround-360.png | 2083791 | fa8921c74fcec392597bea0afdad19e6f182aae59e185ec4c304b0186707e1e3 |
| sprites/base-v014.png | 12010 | c30cf1ad89af3ac40840f33ed9e6998190f564789cedf879be9a54b96e0bf122 |
| sources/base-original-v014.png | 1301426 | 9d5f403b5baa4feee38554ab2e1701e33dd4f651353ad80e3630ba2e4f3518b9 |
| sprites/idle-v014.png | 93069 | c2f3e88dd3968709f0f5aea92c1fe55751bff3706b12f9664778bce0b1650043 |
| sprites/walk-v014.png | 132016 | 6c4c397ba976ae1c73471349cedc4f1a3334ea7aacb53569b721ef0b58baf860 |
| previews/idle-v014.gif | 154168 | 1a6ee5e9e880ba64e400afc2d6eb435b535399d2736921a99e730537104dcce0 |
| previews/walk-v014.gif | 215473 | 0bb4d304060fea032a76b95b087c72155e35fc2a11a6f2bfc573ddd9d16920be |
| rig/v019/RUNE-BOY_v019_rig_tecnico.zip | 294170 | 8dc8dfee59a3b9c483e071c6b70007b2078c054914a2ad063075240bf1ece19a (local histórico comprobado) |

| Recurso | Clasificación | Uso y límites |
|---|---|---|
| Maestro 360° (1672×941 RGB, 8 orientaciones aproximadas y códice separado) | REUTILIZAR referencia | Aprobación artística registrada, no atlas. No fijar ángulos geométricos ni poses técnicas desde el conteo. |
| Base v014 (96×112 RGBA, bbox exclusivo 16,4,74,108) | REUTILIZAR referencia técnica | Pivote suelo (48,108) según manifiesto; 2× cuando corresponda, no reescalar por postura. Vista 3/4 derecha según rig README. |
| idle / walk v014, PNG y GIF | ADAPTAR o reutilizar si QA de RB08 confirma | Pilotos, no combat_idle/evade automáticamente. No rehacer por defecto. |
| rest/read/meditate v016; sleep/listen/write v017 | REUTILIZAR biblioteca; fuera P0 salvo demanda Santuario | Se verificó presencia de seis pares PNG/GIF; exportaciones piloto, no inspección de bytes en esta entrega. v016/017 fuentes aceptadas; props integrados en algunos, deriva reconocida en QA. |
| sources/ | REUTILIZAR apoyo | Listados base-original-v014, idle-original-v014, walk-original-v014, rest/read/meditate-original-v016, activities-original-v017; solo base original v014 hash en este informe. |
| rig v019, rig.json, qa.json, arm-reach-test.gif, rig-parts-review.png | ADAPTAR solo movimiento secundario seguro | Presencia verificada; reconstrucción neutral y prueba brazo documentadas, no rig final ni arma/contacto/defensa. |
| portraits/tovan-portrait-neutral-master.png (1986105 B) | REUTILIZAR retrato si RM-07 lo requiere | Aprobado, listado confirmado, exportación/QA técnica pendiente. No usar como anatomía corporal. |
| portraits/neutral.png (19579 B); reference/anchor.png (2294 B) | CONSERVAR pilotos/histórico, no promover a maestro | No sustituir base v014. No reintroducir v013 retirado. |

Presencia PNG/GIF v016/v017 en sprites/ y previews/ (bytes respectivos): rest 47389/80423; read 26293/56545; meditate 32418/82981; sleep 36968/64935; listen 46796/100190; write 44395/114762. No se afirma QA actual de estos seis.

## 3. Evidencia y QA independiente
Pillow abrió base y atlas recuperados. idle 768×112 RGBA (8 celdas distintas, alfa 0/255); walk 1152×112 RGBA (12 distintas, alfa 0/255). Cada celda tiene bbox inferior exclusivo y=108, sin tocar bordes del atlas/celda según bbox. GIF 288×336: idle 8×240 ms = 1920 ms; walk 12×90 ms = 1080 ms. PASS estructura/tiempo/decodificación; NOT_VERIFIED contacto pie real, naturalidad a velocidad real, continuidad de bucle, anatomía y oclusión cuadro a cuadro, composición P0 y placa. Un bbox igual no garantiza apoyo ni elimina deslizamiento. No declarar aprobación de clip por geometría.

Comparación visual con fuentes reales: `B/qa/rm04/rm04-comparacion-tovan.png` (430×286, 36122 bytes, SHA-256 local 3d0402c897d66b42b8c12e6afd9faf914aa98ca7977a613ce5eda5d5f779d81e); cargada y comprobada por listado Drive. A izquierda base nativa ampliada 2× sin suavizado, a derecha segunda vista del maestro recortada y reducida a altura de pie aproximadamente equivalente (104 px visibles) para comparación; solo margen exterior retocado para evitar vista vecina. Línea de apoyo aproximada. No es sprite nuevo, ni composición 410×502 definitiva. Se reconoce la identidad general (panda, pelo recogido, manto verde/oro y botas); se observan diferencias de dibujo/proporción aparente en cara, pelo, silueta de capa y cinturón/equipo. No afirmar equivalencia de landmarks ni tolerancia ±1 px; orientación y perspectiva aproximadas. La base v014 sigue siendo autoridad de escala técnica; maestro de giro autoridad artística. No sustituir ni mezclar automáticamente. NOT_VERIFIED medidas anatómicas comparables y asimetrías de espalda/perfil, necesarias para aprobación de pose nueva. No se ha identificado un defecto que obligue a reabrir la aprobación artística; sí un bloqueo técnico para nuevas vistas.

## 4. Intake de poses T01–T06 (demanda RB07, no clips)
S04: amenaza anunciada antes de intervención; A esquiva hacia cobertura si viable; B defensa/contraataque compatible; O observar, BARRIER solo si validado y elegible. Daño/impacto/posición y recuperación solo si motor confirma. Guardar antes de animar. No exigir ataque armado para M0.1.

| ID | Vista inicial RB07 | Estado de recursos | Preparación mínima / bloqueo |
|---|---|---|---|
| T01 combat_idle | posterior/frontal 3/4 | ADAPTAR: idle v014 en una vista candidata, posterior técnico FALTANTE | Base fija, pies/pelvis estables, respiración secundaria; reconciliar plano exacto Ojo/Eco. |
| T02 guard_enter/guard | conjunto/frontal | FALTANTE | Pose de guardia sin arma obligatoria; apoyos y manos visibles; confirmar rama/motor. |
| T03 evade_step | conjunto/lateral | FALTANTE | Pose completa de carga/paso/apoyo final a escala fija; cobertura/posición dependen de RM-02/03/07. walk no equivale a esquiva. |
| T04 defend | frontal/3/4 | FALTANTE | Defensa compatible con cuerpo/equipo validado; manos y contacto real; no imponer gesto por BARRIER. |
| T05 hit_react | frontal/3/4 | FALTANTE | Reacción solo si impacto real; conservar anatomía y contacto; no aplicar a esquiva exitosa. |
| T06 recover | conjunto | FALTANTE como familia explícita; ADAPTAR final de pose si válido | Retomar posición y apoyo reales, no resetear estado; RB08 puede reutilizar pose final sin clip extra. |

Todos los nuevos recursos P0 permanecen BLOQUEADOS para producción definitiva hasta reconciliar demanda, vista, geometría y anclas. No se ha creado ninguna pose clave definitiva. Las seis filas son cobertura de actor, no seis nuevos clips obligatorios. Códice de la hoja oficial es referencia de utilería y no arma elegida; ningún arma/agarre nuevo se autoriza sin RM-02/07 y equipo válido. Usar manos libres si compatible. No asumir espejo de bolsos, broches y capa.

## 5. Siguiente acción mínima y devolución a RB10
1. RB10 cruza RM-02/07 y fija vista/plano y rama P0; RB02 confirma ancla de suelo/cobertura y composición. T01 primero, después T03 cuando se confirme la cobertura. H01/H02/H03/H04/H05 pertenecen a RB05/RB08, no RB01.
2. RB01 mide landmarks comparables de la base v014 y recortes maestros de las vistas realmente necesarias, documenta diferencias y resuelve escala/asimetrías con RB08; prepara solo 2–3 poses guía acordadas (no atlas/GIF). Para primera revisión: neutral combate de Tovan en vista confirmada, preparación/transferencia de peso de esquiva si autorizada. Mantener 96×112 (48,108) cuando aplique; si requiere más canvas, justificar sin encoger cuerpo.
3. RB08 revisa reutilización idle/walk a velocidad real y por cuadro; si falla, micro-lote mínimo tras reconciliación; RB07 controla cue/resultado. Sin abrir P1/P2, sin retomar retratos ni nuevos personajes. Si no se resuelve la vista, usar únicamente pose válida/texto como fallback de demo según RB07, no fingir resultado o éxito.

Entrega de ola 1: inventario, hashes y comparativa disponibles. G-A de RM-04 parcialmente verificada (fuentes sí; geometría pendiente); G-B–G-E no superadas. Informe aislado para PR, sin cambios a manifiestos centrales ni otros entregables y sin sustituir archivos existentes. No se afirma validación visual final, transferencia de poses nuevas ni hardware.
