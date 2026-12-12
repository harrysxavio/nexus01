# RM-07 · storyboard M0.1
Cada SVG tiene 410×502 y deriva de los wireframes RB07 v001 del PR #3; marcadores esquemáticos, no maestros ni sprites aprobados. 01/02 decisión; 03/04 esquiva y amenaza (orden por evento); 05 defensa; 06 contexto de cobertura; 07 fallback/cierre demo. Los rótulos son etiquetas de prueba, no guion nuevo. Ver [informe](../../../../docs/RB07_RUNEMOTION_M01.md) y [matriz](cue-matrix.json). Sin QA física, GIF, arte definitivo ni implementación.
- [01-decision.svg](01-decision.svg)
- [02-observar.svg](02-observar.svg)
- [03-eco-esquiva.svg](03-eco-esquiva.svg)
- [04-eco-amenaza.svg](04-eco-amenaza.svg)
- [05-eco-defensa.svg](05-eco-defensa.svg)
- [06-contexto.svg](06-contexto.svg)
- [07-fallback.svg](07-fallback.svg)


## Ola 2 — vigente para M0.1
La única composición autorizada es CONTEXTO. Los siete SVG anteriores son antecedentes de Ola 1, no demanda de múltiples vistas. Ver [maqueta 410×502](context-layout-v002.svg), [coordenadas](context-layout-v002.json), [matriz vigente v002](cue-matrix.json), [QA](qa-ola2-v002.json) y [reporte](../../../../docs/RB07_RM07_M01_OLA2.md). Solo L1 T01/H01/H02; geometría provisional, sin clips ni arte definitivo.


## Ola 3 — layout único vigente
Usar exclusivamente [context-layout-v003.json](context-layout-v003.json) y [QA Ola 3](qa-ola3-v003.json). [Informe y manifiesto de PNGs Drive](../../../../docs/RB07_RM07_M01_OLA3.md). v002 y las demás propuestas son historial. C real y Tovan K0 real, Hilandera reserva provisional hasta poses RGBA. L1 únicamente, G01 oculto.


## Ola 4 — única referencia vigente tras fusión
[context-layout-v004.json](context-layout-v004.json) sustituye v003, que queda histórico. [QA de proyección](qa-ola4-v004.json) y [encargo verificable RB11-07](../../../../docs/RB07_RM07_M01_OLA4.md). T01 2x, Hilandera 1x, ancla (294,246); K0 estática candidata, K1 diagnóstico y K2 bloqueado. Sin nueva cámara ni animaciones; RB11 ejecuta escena/GIF/overlays y QA de píxeles tras gate OAuth.


## 2026-12-12 — reconciliación #96/#106 y pendientes reales
Corte de recibos studio-state `e8ac35765a6b4c081a5bccd202f4ca07a8c9bd42`: 1195 registros, 27 RB07; 14 visuales con dimensiones declaradas 410×502 (2 PNG Drive, 8 SVG GitHub y 4 archivos del paquete Ola5), 13 técnicos sin dimensión aplicable. No corresponde certificar el catálogo global de 1202 registros posterior. Los dos PNG Drive de v003 coinciden exactamente con los SHA, bytes, dimensiones y QA original en qa-ola3-v003.json; recibos RECEIVED_HASH_VERIFIED y thumbnails disponibles. Normalización explícita de ambos por ID existente en design/studio/overrides/rb07-v001.json, lifecycle historical, no nueva aprobación ni archivo duplicado. RB11 verifica recepción. No se han descargado de nuevo los binarios en esta sesión ni inspeccionado pantalla privada.

| Recurso | SHA256 | Bytes | Estado |
|---|---|---:|---|
| context-v003-overlay-410x502.png | `88dddc0708282b7fd1be70250a92979854cedd1bbf97db2f69e2d541b445a24d` | 161452 | Histórico, 410×502, recibo exacto |
| context-v003-preview-410x502.png | `0532241561964813185fdba09b08c76bfc156bc262fcb3e995b85af9e6853e17` | 160759 | Histórico, 410×502, recibo exacto |

Los siete SVG de storyboard y context-layout-v002.svg son antecedentes técnicos, no artes para aprobación; conservar en Archivo técnico. Los cuatro archivos de paquete Ola5: camera-c.png (alias de fondo RB02, corregir custodia sin copiar), context-v004-overlay.png (R2 histórico, no usar anotación obsoleta), context-v004.png y context-v004.gif (evidencia histórica, GIF seis cuadros reportados; no certificar tiempo/frames por dimensión de canvas). No reexportar/duplicar. CONTEXTO v004 con R2 corregido es única referencia, #73/#70/#86 fusionados. Estado de contratos no equivale a aprobación artística. Slot retrato112×112 es geometría UI; reutilizar export128×128 aceptado con escala uniforme, no generar export112 innecesario.

Solicitudes #6–14: ninguna responsabilidad primaria RB07 en este corte. #100–102 RB08/RB01, #104–105 RB05/RB01, #103 backlog de narrativa (la proyección muestra asignación distinta a issue bloqueado, RB10/RB11 deben reconciliar sin activar trabajo fuera de alcance). #109–111 son trabajo de sus custodios; no declarar recepción de candidatos antes de merge y readback. No cierro solicitudes ajenas.

### Defectos fuente comprobados tras #108 (RB11 único escritor UI)
Inspección main 51386050d4608cd8e02f7d2a00b5624e794edb78, no prueba visual del host. app.css últimas reglas: .a01-choice min-height70/font18; .a01-choice-actions .button 66/62px, fuente17/16; .a01-story p 24; .mvp-actions>button 66/64px,17/16; .mvp-story 20px. Restaurar geometría/tokens #73, sin reducción móvil; medir DOM con #86. app.js L92 scaleStage("fit") en cada render y L129 mm nominales * escala CSS sin regla medida: calibración se pierde; preservar modo y medida física de referencia #73, no afirmar mm reales por CSS. L156 paginado fijo Georgia/326/3, división de palabras, sin agrupar frases; L152 reinicia página tras lectura de estado: conservar literal/cursor por instancia y revisión, probar fuentes reales. L72 A20 intro todavía menciona Edris/Fen excluidos por contrato RB03: consumir selección autorizada. No duplicar issue de UX ni modificar código desde RB07; RB11 resolver estos cuatro incumplimientos en sprint existente, probar A01/A20 y reportar capturas/medidas con #86. #99 evidencia reportada de ambos finales y evasión, no aceptación perceptual/física ni todas las intervenciones. No cambiar cámara, motor, reglas, sprites. 
