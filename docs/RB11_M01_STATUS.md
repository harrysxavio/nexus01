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

Metadatos preservados: celdas 96×112, secuencia `0,1,2,3,2,1`, duraciones `560,240,240,480,320,320 ms`, ciclo 2160 ms, raíz in-place. Hashes completos en `~/nexus/out/rb11-t01-reproduction/t01-metadata.json` (privado). Estado sigue `candidate_not_approved`; QA perceptual en tiempo real, revisión visual del propietario, composición y hardware no quedan demostrados por la reproducción.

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

- Workspace NEXUS reutilizado en `/home/harrys/nexus/nexus01`; rama `feature/rb11-rm09-prototype`, HEAD local `84ef656e1b62c06151f2d09c9dd517c3448f06b1`. `origin/main` actualizado a `d7122ef` (PR #31 fusionado); PR #32 sigue draft/open. La rama de PR no se modificó en `main`. No hubo lectura de Drive en esta ejecución; se usó solo el espejo local existente.
- Preflight observado: venv Python 3.12.3, Pillow 12.3.0, NumPy 2.3.5, SQLite 3.45.1; 4 CPU lógicas, ~12 GiB MemAvailable y ~422 GiB libres en SSD. Se limitaron OpenBLAS/OMP a 1 hilo para reproducir T01. No se instalaron herramientas ni se usaron servicios.
- RM09 revalidado desde PR #32: unittest unitario 5/5 PASS; aceptación black-box 9/9 PASS, incluye reinicio real entre procesos, persistencia/rollback, deduplicación/conflicto, resultados diferenciados A/B/O, fallback, aislamiento de campaña y Q01–Q46 46/46 PASS. No animación reproducida; H02 permanece HOLD indefinido, G01 oculto, fin `TECH_CHECKPOINT`. `py_compile` quedó NOT_VERIFIED porque el checkout montado rechazó escritura de `__pycache__` (EROFS); los imports ejecutados por pruebas sí pasaron.
- T01 reproducido con `build_t01.py` desde base-v014 verificada. Atlas SHA-256 `fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426`; key poses `fd7b37705008a9f11b4a1c48b7a548278b7c4125fefb16afb25c0a6de92be9f3`; preview `0233683a4cc7cb4ed377c1810e3b475bb55422eea32a4c039baf5994654d12fb`; GIF `ea768c6858ec5f13d8367ee4847b287f839a87cd27407a009b96c1e35ba3e911`. Los cuatro outputs coinciden byte por byte con el candidato previo. Estado: PASS de reproducibilidad; aprobación perceptual NOT_VERIFIED.
- Composición diagnóstica privada CONTEXTO v003 con C SHA `023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd`, atlas T01 anterior y K0 SHA `2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1`. PNG 410×502 SHA `abc7b90f663576dd823fb0add25b811b6eeb40e4c33f53a25954371604ed515d`; GIF 6 cuadros, 2160 ms, SHA `99cd69b7c3f18b88fcd672746e63d748d961c8c88e0546223e22267a83b97dd3`. Proyección: Tovan alpha bbox `[40,66,156,274)`, ambos rectángulos de apoyo alfa dentro del polígono manual de suelo; K0 bbox proyectada `[207,100,385,254)`, dentro de reserva visible `[206,99,386,254)`, canvas y reserva de soporte. Esto solo verifica geometría raster/manifiesto candidato; contacto físico, oclusión con columna, HUD, calidad perceptual y layout v003 vigente/aprobación quedan NOT_VERIFIED. Se añadió overlay RGBA transparente 410×502 en el paquete privado. G01 no aparece.
- H01/H02: sin nuevos edits ni interpolación. No hubo autorización nueva para acceder a Drive en esta ejecución; se detiene aquí el trabajo gráfico. K0 sigue fallback estático no aprobado; H01 requiere gate explícito RB05/RB08. K1/K2/H02 permanecen bloqueados por los gates de reparación y revisión de RB05/RB08; K2 no se interpoló. Solicitar a custodios revisión localizada antes de continuar.
- Rutas/hashes del reporte QA de composición y archivos son privados bajo `~/nexus/out/runemotion-m01/ola4/rb11-07-v003/`; fuentes originales no modificadas. No se publicó binario. PR correspondiente: #32 draft, pendiente revisión RB10.


### Corrección de hash del overlay (2026-12-09)

El overlay RGBA 410×502 `scene-context-v003-overlay-410x502.png`, creado en `~/nexus/out/runemotion-m01/ola4/rb11-07-v003/`, tiene SHA-256 `99eff1dbd7cedf8e005c4ace3c2957d3ce0f6e41af7eadebd7a7b9f1813ffe8b` (59,108 bytes). Se verificaron dimensiones y modo RGBA; permanece privado y fuera de Git.
