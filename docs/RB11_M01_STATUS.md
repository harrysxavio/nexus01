# RB11 · RuneMotion M0.1 L1 — informe de ejecución

Fecha: 2026-12-09 (America/Santiago)

Rama de entrega: `feature/rb11-rm09-prototype`
PR de revisión (draft): [#32](https://github.com/harrysxavio/nexus01/pull/32)

Base verificada: `809e678c5006ad8cb1ed9f5ae28cb9e3e64b8644` (main, PR #30)
Orden rectora: [Ola 4 RB11](RB10_RUNEMOTION_M01_OLA4_RB11.md), [aceptación RM09 RB06](RB06_RM09_OLA4_ACCEPTANCE.md), [reparación localizada RB05](RB05_RM05_M01_OLA4_V004.md), [layout v004 RB07](RB07_RM07_M01_OLA4.md), [método RB08 PR #31](https://github.com/harrysxavio/nexus01/pull/31) y [lock L1](../design/asset-manifest-rb11-m01-l1.json).

## Verificaciones de acceso y fuente

- La autenticación de GitHub CLI está disponible; no se imprimieron credenciales.
- El remote `nexusdrive` está limitado a scope `drive.readonly`. El propietario confirmó revocación y rotación del OAuth previamente expuesto antes de leer Drive.
- Se consultó únicamente `nexusdrive:RuneBoy`; la copia usó `rclone copy` con `--ignore-existing`, concurrencia 2, sin `sync`, borrados ni escrituras remotas.
- Drive: 631 archivos, 631.426 MiB (662,098,283 bytes). `rclone check --one-way` verificó 631/631, cero diferencias.
- Lock L1: los 12 recursos consultados coinciden exactamente con SHA-256 y bytes del manifiesto. El detalle completo y los IDs de Drive permanecen en el espejo/inventario local privado; no se publican IDs.
- GitHub: PR #14–#30 están fusionados. PR #31 (método RB08 Ola 4) sigue abierto y fue leído como criterio de revisión, no se modificó. PR #2–#4 permanecen abiertos históricos y no se incorporaron.

## RM08 T01 · reproducción

El builder oficial `design/characters/ursak/bambu/tovan/qa/rm08-l1-t01-candidate-v001/build_t01.py` se ejecutó contra `base-v014.png` (SHA del lock), con Python 3.12.3, NumPy 2.3.5 y Pillow 12.3.0 en el venv privado. El primer intento identificó dependencia ausente (`numpy`); se instaló únicamente en el venv, y se anotó junto a Pillow en `prototype/runemotion-m01/requirements-dev.txt`.

Los cuatro outputs reproducidos coinciden byte por byte con hashes de la fuente oficial:

| Salida | Resultado | Validación |
|---|---|---|
| `t01-candidate-atlas.png` | PASS | SHA `fc9bc032…7cb426`, 384×112 RGBA |
| `t01-key-poses.png` | PASS | SHA `fd7b3770…be9f3`, 896×290 RGB |
| `t01-preview-410x502.png` | PASS | SHA `0233683a…14fb`, 410×502 RGB |
| `t01-review.gif` | PASS | SHA `ea768c68…3e911`, 410×502, 6 cuadros |

Metadatos preservados: celdas 96×112, secuencia `0,1,2,3,2,1`, duraciones `560,240,240,480,320,320 ms`, ciclo 2160 ms, raíz in-place. Los hashes completos quedaron en el manifiesto privado del paquete de salida local. Estado sigue `candidate_not_approved`; QA perceptual en tiempo real, revisión visual del propietario, composición y hardware no quedan demostrados por la reproducción.

Se repitió composición y QA real con `context-layout-v004.json`, usando C nativa, K0 estática y T01. QA Pillow/NumPy: 4/4 celdas T01 con bbox `[16,4,74,108)`, 80/80 píxeles de apoyo proyectados por celda dentro de la máscara usable, cero alfa fuera de viewport, seis puntas K0/K1 y cuatro K2 con alfa 255 y muestras radio 2 dentro de reserva/suelo, cero solape alfa actor-actor. C, atlas, K0/K1/K2 y ambas máscaras coincidieron con sus SHA-256; GIF de escena decodifica 6 cuadros con tiempos `[560,240,240,480,320,320]` ms.

La composición omite HUD porque no hay una imagen/render de HUD en las entradas autorizadas; por tanto HUD y oclusión perceptual quedan `NOT_VERIFIED`. No se aplicó la máscara de columna al arte. Los PNG/GIF/overlay y `qa-context-v004.json` permanecen en el paquete local privado; no son export de producción.

## Hilandera H01/H02

- K0, K1 y K2 coinciden con los hashes lockeados; cada uno es RGBA 224×192. K0 tiene bbox alfa `(23,20)-(201,174)`. El detector candidato de RB05 encontró exactamente 40/14/5/24 píxeles neutros de borde en las cuatro ROIs prescritas; la inspección sobre fondos oscuros y claros no permite atribuirlos con certeza a matte en vez de reflejos/material. Se preservó K0 sin cambios; falta gate de revisión RB05/RB08 y no se creó movimiento H01.
- K1 permanece diagnóstico con anatomía pendiente. K2 sigue `QA_BLOCKED_LOCAL_REPAIR_REQUIRED`, con mapeo de raíces, superficies ocultas y longitudes anatómicas sin verificar. RB05/RB08 no aportaron autorización/especificación de reparación localizada; H02 no se generó ni interpoló.
- H01/H02 y la escena final requieren revisión explícita de custodios. Sin nuevos clips ni exports productivos.

## RM09 · demo offline

Se agregó `prototype/runemotion-m01/rm09_cli.py` como única CLI. SQLite actualiza encuentro y evento en una transacción, valida hash/request, rechaza dedup antes de llamar al resolver fixture, verifica read-back y permite reanudar tras proceso nuevo. No abre sockets, no conecta red y no tiene almacenamiento de campaña. H02 permanece HOLD indefinido, G01 oculto, clips no aprobados no se reproducen y la salida termina en `TECH_CHECKPOINT`.

Pruebas unitarias: 5/5 PASS. Harness independiente RB06: 9/9 PASS, incluido black-box en procesos separados, crash-after-commit/reopen, rollback/retry, dedup, protección de efectos y Q01–Q46 (46/46 proyecciones). CLI A/B/O probada; no se reprodujo animación. El ZIP privado v002 de revisión parcial tiene 11 entradas, CRC válido y SHA-256 `ff2991b63ed1bb62e18a446d8f74757c7f8172c2ba563f240144ab14f890c15a`; no se publicó ni incluyó en Git.

## Reconciliación de biblioteca

- Espejo privado en DON-SERVER; inventario CSV/JSON y reportes detallados permanecen locales y con permisos privados.
- Reconciliación: 631 elementos Drive frente a 208 entradas `design/` de GitHub; 7 entradas de Drive se clasifican como duplicados exactos y 3 rutas comunes tienen bytes diferentes (manifiestos compactos frente a variantes extendidas de Drive), conservadas como variantes. No se promovió aprobación por nombre, ruta, fecha o similitud.
- Estados del espejo: 609 `SIN_CLASIFICAR`, 9 `CANDIDATO`, 3 `BLOQUEADO`, 7 filas `DUPLICADO_EXACTO` y 3 `VARIANTE`. Estos valores describen las 631 filas y no aprueban arte.
- Los originales y candidatos permanecen fuera de GitHub. No se subieron binarios ni IDs privados; no se cambió la estructura oficial de `design/`.
- Clasificación de los recursos no revisados individualmente: 609 permanecen explícitamente `SIN_CLASIFICAR`; no se les atribuyó disciplina ni aprobación por heurística. Se corrigió el inventario local para que solo aplique estados del lock RB10 y evidencia de hashes.

## Resultado y bloqueos

| Trabajo | Estado | Alcance comprobado / dueño del siguiente paso |
|---|---|---|
| RB11-01 acceso/aislamiento | PASS | workspace privado y base actualizada |
| RB11-02 lock/copia | PASS | 12/12 lock; biblioteca 631/631 con igualdad de contenido |
| RB11-03 RM09 | PASS técnico | 9/9 aceptación RB06 y 46/46 Q; RB10 revisa |
| RB11-04 T01 | PASS reproducibilidad/píxel | no equivale a aprobación perceptual; RB08/propietario revisan |
| RB11-05 H01 | BLOCKED | K0 se conserva; candidato neutral no distingue matte de material; falta gate RB05/RB08 |
| RB11-06 H02 | BLOCKED | K1/K2 siguen fuentes v003; no se generaron poses ni se interpoló; reparación requiere revisión local RB05/RB08 |
| RB11-07 escena | PARTIAL | composición real y máscaras QA PASS; HUD/oclusiones/percepción pendientes, C requiere propietario |
| RB11-08 paquete final | PARTIAL | demo reproducible; paquete v002 privado; espera insumos válidos H01/H02 y revisiones |
| RB11-09 inventario restante | PARTIAL | catálogo completo local; reconciliación semántica por disciplinas sigue pendiente |

No se afirma cierre L1, validación en placa, aprobación de arte, canon, ruta segura ni campaña completa. RB06/RB08 revisan el contrato/QA y RB10 acepta el PR #32; el propietario conserva aprobación artística y de futuras puertas. No hubo cambios de sistema, servicio, red, disco o firmware.


## RB11-01/03/04/07 · verificación de esta ejecución (2026-12-09)

- Workspace NEXUS existente reutilizado; rama `feature/rb11-rm09-prototype`, HEAD local `84ef656e1b62c06151f2d09c9dd517c3448f06b1`. `origin/main` actualizado a `d7122ef` (PR #31 fusionado); PR #32 sigue draft/open. La rama de PR no se modificó en `main`. No hubo lectura de Drive en esa ejecución; se usó solo el espejo local existente.
- Preflight observado: venv Python 3.12.3, Pillow 12.3.0, NumPy 2.3.5, SQLite 3.45.1; 4 CPU lógicas, ~12 GiB MemAvailable y ~422 GiB libres en SSD. Se limitaron OpenBLAS/OMP a 1 hilo para reproducir T01. No se instalaron herramientas ni se usaron servicios.
- RM09 revalidado desde PR #32: unittest unitario 5/5 PASS; aceptación black-box 9/9 PASS, incluye reinicio real entre procesos, persistencia/rollback, deduplicación/conflicto, resultados diferenciados A/B/O, fallback, aislamiento de campaña y Q01–Q46 46/46 PASS. No animación reproducida; H02 permanece HOLD indefinido, G01 oculto, fin `TECH_CHECKPOINT`. `py_compile` quedó NOT_VERIFIED porque el checkout montado rechazó escritura de `__pycache__` (EROFS); los imports ejecutados por pruebas sí pasaron.
- T01 reproducido con `build_t01.py` desde base-v014 verificada. Atlas SHA-256 `fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426`; key poses `fd7b37705008a9f11b4a1c48b7a548278b7c4125fefb16afb25c0a6de92be9f3`; preview `0233683a4cc7cb4ed377c1810e3b475bb55422eea32a4c039baf5994654d12fb`; GIF `ea768c6858ec5f13d8367ee4847b287f839a87cd27407a009b96c1e35ba3e911`. Los cuatro outputs coinciden byte por byte con el candidato previo. Estado: PASS de reproducibilidad; aprobación perceptual NOT_VERIFIED.
- Composición diagnóstica privada CONTEXTO v003 con C SHA `023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd`, atlas T01 anterior y K0 SHA `2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1`. PNG 410×502 SHA `abc7b90f663576dd823fb0add25b811b6eeb40e4c33f53a25954371604ed515d`; GIF 6 cuadros, 2160 ms, SHA `99cd69b7c3f18b88fcd672746e63d748d961c8c88e0546223e22267a83b97dd3`. Proyección: Tovan alpha bbox `[40,66,156,274)`, ambos rectángulos de apoyo alfa dentro del polígono manual de suelo; K0 bbox proyectada `[207,100,385,254)`, dentro de reserva visible `[206,99,386,254)`, canvas y reserva de soporte. Esto solo verifica geometría raster/manifiesto candidato; contacto físico, oclusión con columna, HUD, calidad perceptual y layout v003 vigente/aprobación quedan NOT_VERIFIED. Se añadió overlay RGBA transparente 410×502 en el paquete privado. G01 no aparece.
- H01/H02: sin nuevos edits ni interpolación. No hubo autorización nueva para acceder a Drive en esta ejecución; se detiene aquí el trabajo gráfico. K0 sigue fallback estático no aprobado; H01 requiere gate explícito RB05/RB08. K1/K2/H02 permanecen bloqueados por los gates de reparación y revisión de RB05/RB08; K2 no se interpoló. Solicitar a custodios revisión localizada antes de continuar.
- Los resultados de composición permanecen en el paquete privado de salida; fuentes originales no modificadas. No se publicó binario. PR correspondiente: #32 draft, pendiente revisión RB10.


### Corrección de hash del overlay (2026-12-09)

El overlay RGBA 410×502 `scene-context-v003-overlay-410x502.png` tiene SHA-256 `99eff1dbd7cedf8e005c4ace3c2957d3ce0f6e41af7eadebd7a7b9f1813ffe8b` (59,108 bytes). Se verificaron dimensiones y modo RGBA; permanece privado y fuera de Git.

## RB11-02/05/06 · verificación autorizada y gate de Hilandera (2026-12-09)

- Tras la confirmación explícita del propietario sobre revocación/rotación OAuth y permiso de solo lectura, se consultó únicamente `nexusdrive:RuneBoy`. Con rclone v1.60.1-DEV se leyeron las 12 rutas exactas del manifiesto L1; bytes y SHA-256 remotos coincidieron 12/12. El espejo local ya coincidía 12/12, por lo que no hubo copia ni escritura remota. No se leyeron ni registraron credenciales o IDs de Drive.
- El inspector `tools/runemotion-m01/inspect_hilandera_source.py` (SHA-256 `2f10166ce9cee4e5488796c39c070c034db5cbdbf32d031246e14335fd3537a5`) verificó K0/K1/K2, V08, dos evidencias RM05 y C contra SHA/bytes declarados. Python 3.12.3 y Pillow 12.3.0; `py_compile`, `git diff --check` y ejecución del inspector PASS.
- QA raster: K0/K1/K2 224×192 RGBA alfa binaria; filas K0/K1 y cuatro ventanas de apoyo K2 idénticas exactamente; ventanas de puntas levantadas antiguas vacías. PASS. Detector neutro K0 encontró 40/14/5/24 píxeles candidatos en ROIs; su clasificación matte/material es NOT_VERIFIED tras revisión oscura, clara y sobre C. No se modificó K0.
- Hoja privada K0 `k0-matte-review-dark-light-context.png`: SHA `2172d9f35cbd822cee12caf2792569f9e6d3fd2277721be9db5422d4a00eaea2`, 2688×1012, 289,302 bytes. Hoja K1/K2 `k1-k2-search-regions-6x.png`: SHA `466520a6d379a6992cf4bcda481a62e19b7819277fd90205b703e8529e58aed5`, 1344×864, 94,371 bytes. Ambas y el JSON QA permanecen privados bajo `out/`.
- H01 sigue BLOCKED hasta clasificación/aceptación explícita RB05/RB08 de K0. H02 sigue BLOCKED: no hay mapa de capas/underpaint para reconstruir las uniones elevadas R1/R2 y L1/L2 desde la pose plana sin inferir anatomía. K0/K1/K2 no se editaron; K2 no se interpoló ni se generó clip. PR #33 (`feature/rb11-hilandera-source-qa`) contiene inspector y preguntas localizadas a custodios, sin binarios.

## RB11 · Ola 5 · P0-A/P0-B (2026-12-09)

- Trabajo: `RB11-O5-VISUAL-01`. Base: `e47365efd09e9314b53a181b1bb27b8cf4bb9fd1` (PR #34 integrado). Rama incremental: `feature/rb11-ola5-visual-demo`.
- Entradas: T01 GIF `ea768c6858ec5f13d8367ee4847b287f839a87cd27407a009b96c1e35ba3e911`; Cámara C `023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd`; composición v004 PNG `5b3ee1872814a252e212db7756427b4b0128587345131bbfe6afae22c217a266`, GIF `cd0bb4f89d97d10a6d5c69ac0d3ac15b476e7ceeb715a373a1c56c977accd6a4`, overlay `b5e19006f0a587a04d5023334f5260cd12b752d443fda934cea3ed1e84821103`; hoja K0 `2172d9f35cbd822cee12caf2792569f9e6d3fd2277721be9db5422d4a00eaea2`; hoja de defectos K1/K2 `466520a6d379a6992cf4bcda481a62e19b7819277fd90205b703e8529e58aed5`.
- Herramientas: Python 3.12.3, Pillow 12.3.0, SQLite 3.45.1. Tkinter no está disponible en DON-SERVER (`NOT_VERIFIED` para ejecución gráfica); no se instaló. Sin Drive, servidores, puertos, cambios de red o copia de binarios a Git.
- Operaciones reproducibles: `tools/runemotion-m01/build_ola5_review_package.py` copia siete recursos existentes, genera manifiesto SHA-256 y HTML autocontenido con los controles visuales de v004; los replays A/B/O se capturan llamando al adaptador fino y al CLI RM09 existente con bases fixture aisladas. `prototype/runemotion-m01/visual_adapter.py` reenvía init/announce/submit/resume/skip al único CLI/Store/resolver/director existente; no implementa resolución en JavaScript. `tests/test_rm09_visual_adapter.py` cubre integración y reinicio.
- Paquete privado: `RB11-Ola5-L1-visual-review-20261209.zip`, 4,920,013 bytes, SHA-256 `ba384c60b71e5458490d7f73688e5aac91a84d4c413f98114b4a2fd73bd628ee`. HTML `index.html`: 3,355,378 bytes, SHA-256 `a029927aa77f4f03264cbbaba5d3708d7f01ce485b802ddc8838f5fca1406777`. 11 entradas ZIP, CRC PASS, siete SHA de recursos PASS, sin referencias externas. Capturas reales: A `EVADE_OK`, B `DEFEND_OK_NO_COUNTER`, O `EVADE_OK`; `TECH_CHECKPOINT`, fallback y no escritura de campaña. La página es visor offline, no gameplay. K0 estática candidata, no H01 terminada.
- Layout: se conserva CONTEXTO v004 y sus recursos reales. La rasterización proyecta R2 local `(62,159)` a `(244,239)`; overlay/layout conservados aún indican `(243,239)`. Registrado para corrección de metadatos por RB07; no se movió arte ni se creó otra variante.
- Pruebas ejecutadas: unitarias RM09 5/5 PASS; aceptación RB06 9/9 PASS, Q01–Q46 46/46 PASS; integración adaptador 3/3 PASS; `py_compile`, `git diff --check`, CRC ZIP y SHA de siete recursos PASS. GUI Tk NOT_VERIFIED por dependencia ausente. Recuperación del archivo prevista por SSH/SFTP existente sobre Tailscale; conectividad de extremo a extremo del cliente móvil no verificada.
- P0-C/P0-D: H01 y H02 no generados; quedan bloqueados hasta la aceptación/correcciones de RB05/RB08. K1/K2 no interpoladas, no se usaron ROIs como máscaras. Próxima revisión: RB10 (código/prototipo y paquete visual); RB07 (metadato R2); propietario/RB05/RB08 (arte y gates). PR incremental: #38 abierto y listo para revisión de RB10; URL https://github.com/harrysxavio/nexus01/pull/38.


## RB11-MVP-01 · prioridad MVP jugable (2026-12-09)

- **Base:** `d2520eb7b75e7eccd2087d4b999b6697aab85483` (PR #44 ya integrado). **Rama:** `feature/rb11-rm09-functional-mvp`. Sin cambios directos a `main` ni merge.
- **Orden/contratos leídos:** `docs/RB10_MVP_JUGABLE_01.md` SHA-256 `45de7de69fd8082ef9ec1b6fee2c85d2cdb2d2fe6fa12aff1e3db00a159612e2`; dictamen `docs/RB06_NEXUS_STUDIO_RM09_REVIEW_V001.md` SHA-256 `d8c580548d6c071a21a30a9e8dee6a04673f76846f1c4c558aa36a8292b264de`; RM02 A20 SHA-256 `45e91a0435d4d6b00f9bedeb9ce16f12104df942d693b53ac8d4e314810eb2fc`; cue matrix SHA-256 `b20f777120fb8f0ec8f3a8c562112ee0b663eab840b512128ca3c10aaf8456ab`; layout CONTEXTO v004 SHA-256 `5bd81eddf590b9e652ead08ba3dd40d0d5c5f7c6335bedc42f21563431513482`.
- **Recursos:** `prototype/runemotion-m01/manifest-mvp-01-v001.json` SHA-256 `39b82262465d28a5970e46fd592e814db131d626124c3198cb534da7ac10cf09`; enumera seis referencias existentes (E, G, C, walk v014, T01 y K0), con hashes/dimensiones/estados de origen. No copia binarios al repositorio ni promueve clasificaciones.
- **Cambios:** correcciones F01–F05/W01–W04 en la ruta web RM09; almacenamiento de sesiones MVP separado del namespace histórico; Store/RM02 resolver/director existentes conservados; escritura y read-back antes de presentar; retry idempotente, conflicto de payload rechazado y reconciliación en reanudación. El landing prioriza jugar/continuar/laboratorio y conserva recursos, pendientes y archivo técnico. Recorrido 410×502 E→G→C usa imágenes y walk v014 reales; amenaza HOLD sin reloj/daño; las sugerencias A/B/O pasan al resolver, sin UI de fixtures. Las salidas terminan en `TECH_CHECKPOINT` y no escriben campaña.
- **Política del fixture MVP-01:** base común `evade=1`, `defend=1`; sugerencia A agrega 2 a evade, B agrega 2 a defend, O agrega 0; empate estable evade. No declara contacto, daño, coste, cobertura, cambio de posición ni desplazamiento. La lógica vive en el resolver RM09/Python, no se duplica en JavaScript. G01 no aparece como opción utilizable hasta validar el binding.
- **Herramientas/versiones:** Python 3.12.3; SQLite (stdlib); Playwright Python 1.65.3 con Chromium Headless Shell Chrome for Testing 159.0.8154.6; FFprobe 6.1.1. No se instaló dependencia ni servidor gráfico.
- **Operaciones reproducibles:** `python3 -m py_compile prototype/runemotion-m01/engine.py prototype/runemotion-m01/rm09_cli.py tools/nexus-studio/app.py tools/nexus-studio/rm09_bridge.py`; `python3 -m unittest discover -s prototype/runemotion-m01/tests -q`; `python3 -m unittest discover -s tests -p test_rm09_acceptance.py -q`; `python3 -m unittest discover -s tests/nexus_studio -p test_portal.py -q`; `python3 -m unittest discover -s tests -p test_rm09_visual_adapter.py -q`; `git diff --check`.
- **Pruebas:** unitarias RM09 5/5 PASS; aceptación RB06 9/9 PASS, incluyendo Q01–Q46 46/46, reinicio/rollback/retry/idempotencia; portal 14/14 PASS, 1 test opcional de ZIP privado omitido por falta de fixture de entorno; adaptador visual 3/3 PASS. Chromium por URL tailnet real: desktop 1440×1080; inicio, recorrido, A→evade, B→defend, O→evade, TECH_CHECKPOINT, reload/reanudación PASS; doble clic deja exactamente 1 evento. Interrupción HTTP 503 inyectada antes del backend deja 0 eventos; Continuar reconcilia PRE_DECISION y reintentar produce exactamente 1 evento, revisión 1. La notificación de red 503 fue la única señal esperada en la consola; errores JS/consola restantes 0. En móvil 390×844 con toque: recorrido y resultado B PASS, documento 390 px sin overflow horizontal, errores consola 0.
- **Build servido:** `d5b242672b117443f17108069f1a70882c465927f7dccbad53b3f52c031894df`, runtime `nexus-studio-rm09-mvp`, engine `prototype/runemotion-m01/rm09_cli.py`, `campaign_write=false`. Servicio existente `nexus-studio.service` activo en su loopback autorizado; la ruta Tailscale `/studio/` sirve este build. Ovis/red/configuración permanecen sin cambios.
- **Evidencia privada:** capturas reales de navegador y `mvp-functional-evidence-v001.json` fuera de Git, bajo el directorio privado de resultados Chromium. SHA-256 del informe `c42df6c9cabae81b6f25bd21ca0448c0b57094fde8393abfd357d1c52f5ab8b0`. Capturas incluyen inicio, walk, HOLD, rechazo visual del guardado no confirmado, salidas A/B/O, reload, doble clic y recorrido móvil. Hashes individuales están en ese JSON privado; no se publican capturas ni binarios en GitHub.
- **Bloqueos/revisión:** H01 permanece sin clip validado; Hilandera se muestra como K0 estática. H02 no se intenta hasta corrección/aceptación de RB05/RB08; no se interpola K2. G01/BARRIER sigue bloqueado por binding no validado. No hay anclas autorizadas para acciones físicas diferenciadas; el MVP muestra decisión/resultados deterministas sin fingir desplazamiento/contacto/daño/coste. No es campaña ni Jugable-01 completa; arte y reglas continúan candidatos de laboratorio. Revisión requerida: RB06 (simulador y contratos), RB10 (build/alcance), RB07/RB08/RB05 (recursos y gates); PR incremental pendiente de crear.
