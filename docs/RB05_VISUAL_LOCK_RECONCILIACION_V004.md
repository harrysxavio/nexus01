# RB05 — Reconciliación de correcciones y Visual Lock v004
Fecha 2026-12-12. Delta sobre PR #109 (abierto). No nuevos PNG, no duplicar arte, no fusionar PR ni modificar runtime. Consultada rama studio-state, blob 16a788e255ca293b947104394f3756a640a6779a: publisher.last_error=null, cursor 27, 1202 registros, solicitudes 10–14 todavía pending_assignment sin vínculo/recepción de revisiones nuevas. No afirmar cierre por GitHub ni sincronización futura. 

## 1. Revisión independiente real
- [Issue #104, comentario RB01](https://github.com/harrysxavio/nexus01/issues/104#issuecomment-7657412626): SHA exactos neutral/reconocimiento v002 y export, 23.195 píxeles, bbox [486,163,708,393), export LANCZOS exacto, identidad PASS, diferencia clara de boca/ojos a 128. Lectura como reconocimiento cordial/sonrisa, no sorpresa inequívoca. RB05 acepta intención de reconocimiento contextual de la letra en A01.S02; no imponer alegría, sorpresa fuerte, consentimiento ni un estado adicional. Decisión artística del propietario pendiente.
- [Issue #105, comentario RB01](https://github.com/harrysxavio/nexus01/issues/105#issuecomment-7657413073): SHA exactos incertidumbre v004 y export, 18.960 píxeles, bbox [485,162,707,381), export LANCZOS exacto, identidad PASS y boca curvada/ojo/ceja de preocupación diferenciada a 128, favorable para revisión del propietario. No sustituir neutral ni aprobar por inferencia.
- RB05 reabrió comparativa real de Ivar, comparativa de identidad bestiario #94 y comparación Centinela corregido #94; revalida dictámenes estáticos anteriores por bytes exactos. Ninguna nueva revisión artística del propietario de estos SHA se observó en la proyección consultada. No regenerar variantes por mera falta de recepción.

## 2. Lectura de retorno Drive
Se descargaron de nuevo 17 PNG únicos desde las carpetas oficiales, se decodificaron con Pillow y se calculó SHA-256 sobre bytes descargados. Todos coinciden con sus manifiestos/fuentes. 15 son artefactos de los overrides, 2 son maestros neutral de #59; no confundir con las otras 23 filas locales de auditoría #106 ni con el inventario global. RGBA de las 4 poses corporales alfa exactamente {0,255}; las cuatro exportaciones 128 de Ivar nuevo y Maela v001 coinciden pixel a pixel con LANCZOS desde sus fuentes. No se transfirieron duplicados ni se cambió el arte.
| Archivo | Bytes | SHA-256 | Dimensiones / formato |
|---|---:|---|---|
| ivar-portrait-reconocimiento-v002-master.png | 1014331 | `b9b4d6d5d657f594976c6825d379a2ce3834450dec68a2ccc9c6ae6ad883b8c6` | 887×887 RGB |
| ivar-portrait-reconocimiento-v002-128.png | 29650 | `7758df3c60c3b4f546fb3e815c5165c281df67901cdc5849b7516e8c23d13bac` | 128×128 RGB |
| ivar-portrait-incertidumbre-v004-master.png | 1016576 | `d3725e5fb5411aa58afd607bdf509697e99b096864da9fe4afdecc792e58262c` | 887×887 RGB |
| ivar-portrait-incertidumbre-v004-128.png | 29694 | `f15a1d5f6994a19cf59ae8d0dac50a446ce0b5beeefb048c3bde6856b35bf1dc` | 128×128 RGB |
| ivar-reconocimiento-comparativa-410x502.png | 207457 | `1a14247f610806e60d4e85b89a2371353103b770ef598c0b64e7b0f0880938e1` | 1290×680 RGB |
| ivar-incertidumbre-comparativa-410x502.png | 203532 | `32c72923f9bbfae2fa044c8f2089b6b28eaa9aa252729ee4aeb44a38fa519e85` | 1290×680 RGB |
| ivar-expresiones-comparativa-facial.png | 164526 | `35f762fe7dfcc90914d30270d26b27576adc2e8da37601da1aa16af1f4e4efa3` | 800×435 RGB |
| ivar-portrait-neutral-master-candidate-v001.png | 1020817 | `41a1cc6df88c07f61c2ad1450a2d467eaa4ea4dad1d9dabf086b044d99069adc` | 887×887 RGB |
| maela-portrait-neutral-master-candidate-v001.png | 1011462 | `d7d238edec081b32238f5292b33a1e2851dfcb30e00d4f778738cfc3eef050e1` | 887×887 RGB |
| maela-portrait-cordial-v001-master.png | 1011217 | `185fe9f96d3051978ba397a9a8c44ea850a64e99b8ee3002767f55c5c77658af` | 887×887 RGB |
| maela-portrait-cordial-v001-128.png | 29160 | `9938f51ddf50ff439d102c6b4a7e7f5637f9cdcd3b015d3f0a60cf0f4d5b56ba` | 128×128 RGB |
| maela-portrait-seria-v001-master.png | 1010834 | `40877299d840c24b005c23a5d4c96a1167870b430d034ca16849b35a8bf8ba42` | 887×887 RGB |
| maela-portrait-seria-v001-128.png | 29151 | `90a9a9e1572dcbec01679f8cea6eae1e70095041d657ffe392e538c8bad0bb89` | 128×128 RGB |
| centinela-k0-v001.png | 40553 | `c9acb9d084b9b002bc1517b9960f6a9e0f9ca438d9c960db74516114cc2622de` | 160×256 RGBA |
| centinela-anticipacion-v003.png | 40558 | `178768ba766ca29428e7254b467974bad27dcda4b77bc691e8fa1600b7b8464f` | 160×256 RGBA |
| acechador-k0-v002.png | 32300 | `c461d698e95c6315b9f3cde13fff3f83c6cdcb2597779df275ff2c0ce1561b51` | 192×160 RGBA |
| capitan-k0-v001.png | 42372 | `74ac4b1807b87992840768e716adf5e268947c8624b5b1d9adc3941800a93d11` | 160×256 RGBA |

## 3. Corrección del contrato de intercambio
[Finding P1 del PR #109](https://github.com/harrysxavio/nexus01/pull/109#discussion_r4899951823): correction_workboard() consume correction_links dentro del record del override; el JSON independiente no basta. Incorporar cinco links exactos: source.asset_id, revision, sha256, path iguales a ledger; target_artifact_id expression-source y evidence_artifact_ids context-review/portrait-128 (existentes dentro del mismo record), status candidate. Conservar las cinco solicitudes y dos grupos; no generar cinco retratos. No inventar IDs de target Studio.
La implementación actual de review_center usa qa.visual_lock explícito y no deduce identidad de qa.perceptual. Incorporar gate explícito a ocho candidatos vigentes de RB05 (Maela cordial/seria, Ivar reconocimiento v002/incertidumbre v004, Centinela K0/anticipación v003, Capitán K0 y Acechador K0 v002); respaldo #94 para los seis anteriores, y comentarios independientes RB01 para Ivar. Identidad estática PASS no implica aprobación artística, continuidad, integración ni placa. No cambiar el dictamen de legibilidad de los históricos. Comparativas de QA no son targets de aprobación. Para Maela/Ivar neutrales, fuente ya aceptada exactamente por propietario según #72; el adaptador especial aún construye qa.perceptual sin qa.visual_lock: RB11 debe consumir gate del custodio que consta en manifiesto neutral, sin requerir repetir decisiones de arte ni declarar canon. 

## 4. Handoff y límites
PR #109 debe incluir esta reconciliación y los links exactos; esperar merge autorizado y recepción real del índice. Los dos candidatos están materialmente listos para revisión artística tras recepción; mantener NEXUS-STATUS in_progress mientras no se verifique la recepción/ID exacto en Studio. RB11 comprueba target hashes, IDs, related_revisions y comparison_artifacts para las cinco solicitudes, y publica recibos. Si la UI especial de expresiones omite correction_links de la fila de entrega o muestra PR #80 fijo, corregir adaptador (responsabilidad RB11); workboard lee directamente override. RB10 decide revisión y merge, no cerrar issue hasta decisión exacta. 
Centinela anticipación estática PASS, NO continuidad de animación; mantener #78 reposo independiente. K0 de Capitán y Acechador son bases, no combate autorizado. Hilandera K0/H01 existentes intactos, H02 aún bloqueada; no expandir sin pose consistente. No inventar progreso de otros RB ni rehacer catálogo. Auditoría dimensional #106 se complementa con lectura de retorno de 17 archivos exactos; otras filas anteriores mantienen alcance local, no recepción universal.
