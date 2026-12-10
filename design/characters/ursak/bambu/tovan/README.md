# Tovan · Ursak Bambú — índice activo
## Referencias vigentes
- Hoja maestra aprobada: `reference/tovan-turnaround-360.png` (Drive, ocho orientaciones; QA anatómica pendiente).
- Base técnica: `sprites/base-v014.png`, 96×112, pivote (48,108). No reemplazar con una reducción automática de la nueva hoja. Rig v0.19 depende de esta base.
- `reference/anchor.png` (80×96) es ancla histórica citada por la biblia, no fuente de producción. `portraits/neutral.png` es el piloto histórico conservado por dependencias; el retrato maestro vigente es `portraits/tovan-portrait-neutral-master.png` (ver RB01-P01).
## Recursos utilizables (pilotos)
| Lote | Clips | Registro |
|---|---|---|
| v0.14 | idle, walk | [metadatos](clip-manifest-v014.json) · [QA](QA_V014.md) |
| v0.16 | rest, read, meditate | [metadatos](clip-manifest-v016.json) · [QA](QA_V016.md) |
| v0.17 | sleep, listen, write | [metadatos](clip-manifest-v017.json) · [QA](QA_V017.md) |
Fuentes en sources/, sprites en sprites/, GIF de revisión en previews/. Conservar hasta que un reemplazo del rig se apruebe. No considerar animaciones finales ni validadas en placa.
## Rig Lab
[Paquete técnico v0.19](rig/v019/README.md) conservado: código, 15 piezas, metadatos y prueba de brazo. No eliminar mientras no exista sustituto verificado. Pendientes superficies ocultas, agarres, posturas sentadas y GIF aprobados.
## Limpieza
Las versiones de giro anteriores y los sprites/animaciones de 80×96 sustituidos se retiraron de Drive. No importar el ZIP v0.13. [Registro de recursos vigentes](../../../../asset-manifest-ursak-turnarounds.json). Consultar [estándar](../../../../../docs/CHARACTER_CREATION_STANDARD.md).

## Retrato neutral aprobado — RB01-P01
`portraits/tovan-portrait-neutral-master.png` en Drive (1986105 bytes, verificado por listado). Fuente artística aprobada por propietario, no sprite ni exportación runtime. Mantener identidad facial del sprite v0.14 y validar discrepancias antes de reducir a 128×128. No sustituir `portraits/neutral.png` piloto hasta verificar dependencias y exportación.

## Sprite-First v001 — delta de custodia (2026-12-09)
Orden directa del propietario/RB10: alta calidad mediante poses completas, no rigs completos; Tovan primero. Conserva [orden MVP](../../../../../docs/RB10_MVP_JUGABLE_01.md), [estándar Studio](../../../../../docs/RB10_NEXUS_STUDIO_STANDARD_V001.md), y [dictamen RB08](../../../../../docs/RB08_NEXUS_STUDIO_L1_REVIEW_V001.md). Base consultada `8162ba6c795638062b4c2b36f3e4c6d8bf6d3712`. No nuevo inventario ni cambios a portal/runtime. La hoja maestra y el retrato neutral fueron recuperados de Drive y SHA-256 local cotejado con metadata remota: maestro corporal `fa8921c74fcec392597bea0afdad19e6f182aae59e185ec4c304b0186707e1e3`, retrato neutral `06a5e7b35bf7b084d637d73523e32a97e549d1a2c0555cd4f7b9c210ff146ad2`. Conservar v014 como base técnica del piloto y maestro como autoridad artística; no sustituir T01 #25 ni reactivar walk defectuoso automáticamente.

### Recursos reales incrementales
- `portraits/candidates/sprite-first-v001/tovan-portrait-neutral-128-candidate.png`: RGB 128×128, 30.988 bytes, derivado por reducción Lanczos del maestro aprobado sin recorte/redibujo, fondo original opaco. Candidato para revisión de legibilidad; no reemplaza `neutral.png` ni se declara exportación final o integración. SHA256 y procedencia en [manifiesto existente](../../../../asset-manifest-raider-portraits.json).
- `qa/sprite-first-v001/tovan-existing-poses-review.png`: lámina QA 1100×1995, 341.826 bytes, comparación de K0 y 24 celdas completas reales de rest/read/meditate v016 y sleep/listen/write v017. Escala común 2× nearest, sin modificar píxeles de actores, apoyo inferior exclusivo 108, 25/25 celdas abiertas, 7/7 hashes originales locales cotejados con Drive; no atlas ni animaciones nuevas. Inspección visual estática: objetos integrados (roca, libro, manta), diferencias de expresión y detalle entre poses; no certificar coherencia anatómica absoluta, contacto físico ni naturalidad temporal. Mantener manifiestos y tiempos originales.
Ambos PNG de delta cargados en Drive, nombre/tamaño y SHA256 remoto coinciden con local. RB11 puede indexarlos al sincronizar, sin importar como aprobados ni duplicar poses individuales. Los originales se mantienen intactos.

### Expresiones y equipamiento
Neutral es el único maestro expresivo aprobado. Prioridad vigente: curioso, alegre, preocupado, determinado. Dos intentos gráficos no superaron identidad (trenza, forma del broche y rostro alterados; segundo intento además mezcló ilustración de interfaz y elementos no verificados); descartados de producción, sin carga a Drive ni promoción de estado. No contabilizarlos como recursos. Se congela expansión masiva de expresiones y otros Raiders. Próxima intervención artística: edición localizada de ojos/cejas/boca del retrato aprobado, conservar geometría, peinado, pelaje, broche y capa. Comparar con neutral y revisar a 128×128; propietario aprueba cada expresión.

### Handoff de poses y equipo (solo demandas efectivas)
RB08 conserva autoría de clips: reutilizar base, T01 candidato #25 y clips v016/v017 según necesidad y QA. `listen` ofrece poses sociales de escucha; `read/write` ofrecen actividad con libro, `rest/meditate/sleep` reposo y actividad. No generar nuevas poses de cuerpo para estas acciones sin defecto concreto. Para MVP, RB08/RB11 confirman qué poses completas mínimas de esquiva/defensa faltan, preservando K0 y anclas existentes (RM-04 Ola 3), RB07 CONTEXTO v004; no abrir catálogo L2/L3 general. Walk v014 presenta halo según RB08; reparación focal solo si necesaria para recorrido. No duplicar producción ni declarar combate terminado. 
La hoja de giro contiene códice suelto como referencia artística, no sprite RGBA listo. Libro/roca/manta de los clips existentes están incorporados: no extraerlos dejando huecos, no prometer vestimenta intercambiable sin superficies ocultas. Si una pose nueva exige accesorio, acordar con RB08 mano/sujeción, ancla local, orden delante/detrás, máscara y oclusión por pose; usar props separados únicamente con compatibilidad comprobada. Sin nuevos equipos/armas obligatorios. Maela e Ivar: no se localizaron registros por esos nombres en rutas del árbol main consultado; no afirmar que no existan en Drive ni inventar IDs. Solicitar a RB05 referencia vigente y demanda concreta antes de intervenir, sin crear nuevos NPC ni Raiders por defecto. No se envió mensaje directo a otros chats: este delta es el handoff para RB08/RB05/RB11.

Estado: originales aprobados en arte conservados; exportación neutral candidata y lámina QA transferidas; cuatro expresiones pendientes, QA de identidad entre derivados y sprite, movimiento, equipo modular e integración no validados. Sin rig nuevo, animación, firmware, backend ni IA. No publicar IDs privados de Drive en Git.
