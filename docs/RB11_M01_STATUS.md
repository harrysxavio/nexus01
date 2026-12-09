# RB11 · RuneMotion M0.1 L1 — informe de ejecución

Fecha: 2026-12-09 (America/Santiago)

Rama de entrega: `feature/rb11-rm09-prototype`

Base verificada: `165f542cf89695bd124155e5591bb1fbfb2a2b1c` (main, PR #27)
Orden rectora: [Ola 4 RB11](RB10_RUNEMOTION_M01_OLA4_RB11.md) y [lock L1](../design/asset-manifest-rb11-m01-l1.json).

## Verificaciones de acceso y fuente

- La autenticación de GitHub CLI está disponible; no se imprimieron credenciales.
- El remote `nexusdrive` está limitado a scope `drive.readonly`. El propietario confirmó revocación y rotación del OAuth previamente expuesto antes de leer Drive.
- Se consultó únicamente `nexusdrive:RuneBoy`; la copia usó `rclone copy` con `--ignore-existing`, concurrencia 2, sin `sync`, borrados ni escrituras remotas.
- Drive: 631 archivos, 631.426 MiB (662,098,283 bytes). `rclone check --one-way` verificó 631/631, cero diferencias.
- Lock L1: los 12 recursos consultados coinciden exactamente con SHA-256 y bytes del manifiesto. El detalle completo y los IDs de Drive permanecen en el espejo/inventario local privado; no se publican IDs.
- GitHub: PR #14–#27 están fusionados; PR #2–#4 permanecen abiertos históricos y no se incorporaron. Ningún PR pendiente existente cubre este alcance.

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

Se generó adicionalmente una composición diagnóstica de cuatro stills sobre Cámara C usando T01 y K0 en anclas/pivotes candidatos de `context-layout-v003.json`. Está rotulada como QA, no usa máscara de columna y no establece oclusión, colisión, aprobación ni integración. Outputs privados: `~/nexus/out/runemotion-l1/`.

## Hilandera H01/H02

- K0, K1 y K2 coinciden con los hashes lockeados; cada uno es RGBA 224×192. K0 tiene bbox alfa `(23,20)-(201,174)`. Su fuente está en estado candidato de revisión; no se infirieron raíces ocultas ni se creó movimiento H01.
- K1 permanece diagnóstico con anatomía pendiente. K2 sigue `QA_BLOCKED_LOCAL_REPAIR_REQUIRED`, con mapeo de raíces, superficies ocultas y longitudes anatómicas sin verificar. RB05/RB08 no aportaron autorización/especificación de reparación localizada; H02 no se generó ni interpoló.
- H01/H02 y la escena final requieren revisión explícita de custodios. Sin nuevos clips ni exports productivos.

## RM09 · demo offline

Se agregó `prototype/runemotion-m01/` con CLI Python/SQLite, fixtures explícitas, pruebas y documentación. No abre sockets ni invoca un resolver. La demo muestra H02 HOLD indefinido (sin timer/autoplay/mutación), G01 oculto por defecto, persiste un resultado de fixture y reanuda por lectura; la misma clave/payload es idempotente y el cambio de payload se rechaza. Campos de campaña están prohibidos. Las consecuencias solo salen tras commit y recibo/read-back válidos. No es runtime, backend productivo ni autorización de integración.

Pruebas: `python3 -m unittest discover -s tests -v` — 6/6 PASS. Prueba CLI: `--run A` y `--resume fixture:event:A` — PASS; no se reprodujo animación y la salida termina en `TECH_CHECKPOINT`. Se preparó un ZIP privado de revisión parcial en el workspace local; no se publicó ni incluyó en Git.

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
| RB11-03 RM09 | PASS técnico | demo offline escritorio; RB06 revisa contrato, RB10 acepta |
| RB11-04 T01 | PASS reproducibilidad | no equivale a aprobación visual; RB08/propietario revisan |
| RB11-05 H01 | BLOCKED | falta gate de contorno/oclusiones/revisión fuente RB05/RB08 |
| RB11-06 H02 | BLOCKED | K1/K2 requieren especificación y reparación aprobada RB05/RB08 |
| RB11-07 escena | PARTIAL | still diagnóstica T01/K0; layout/oclusiones pertenecen a RB07; C requiere propietario |
| RB11-08 paquete final | PARTIAL | demo reproducible; espera insumos válidos H01/H02 y revisiones; ZIP futuro será privado |
| RB11-09 inventario restante | PARTIAL | catálogo completo local; reconciliación semántica por disciplinas sigue pendiente |

No se afirma cierre L1, validación en placa, aprobación de arte, canon, ruta segura ni campaña completa. RB10 debe revisar el PR y asignar las revisiones explícitas. El propietario conserva aprobación artística y de futuras puertas. No hubo cambios de sistema, servicio, red, disco o firmware.
