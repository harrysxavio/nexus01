# RB04 — Reproductor de revisión de atlas v001

Entrega de código aislado para reutilización RB11. No modifica Studio, RM09, canon, poder, evento, estado ni reglas. Consume exactamente los manifiestos y atlas de #174 y #179. No pretende reemplazar el laboratorio existente ni crear catálogo paralelo de aprobación.

## Resultados reales
- 12 atlas SHA cotejados con manifiestos, 5 maestros cotejados, 177 cuadros.
- Chromium headless 390×844: 177 cuadros dibujados, 177 rectángulos dentro del atlas, 177 comprobaciones de exterior del viewport intacto, 378 comprobaciones de límites temporales/fin/modo reducido; controles PASS, sin overflow horizontal, errores JS ni peticiones HTTP externas.
- Evidencia: `tools/rb04/playback-review-v001/qa-report.json`. HTML autónomo privado 2.606.453 bytes, SHA-256 4cd10f30be11d6a6673be98ea53b012fc141f5caa7f89b1ebb3554a962d3426c. HTML y captura no se suben a GitHub: contienen arte. Drive `design/effects/playback-review-v001/`: 7 archivos SHA-256, nombre, tamaño y carpeta cotejados con metadata remota.
- Se encontraron copias locales divergentes de FXP03_atlas.png, FXP03_context_peak.png y FXS03_atlas.png. Recuperadas desde Drive, las tres SHA coinciden con #179. Se usó un staging separado; sin sobrescribir originales remotos ni declarar pérdida de arte. El generador falla ante hash incorrecto.
- La vista usa geometría de demo, personajes estáticos, y crop proporcional de galería. No son anclas de juego ni evidencia de animación corporal o de aceptación artística. Reproducción de prueba sin conexión a motor.

## Reproducir
Desde el directorio de código `tools/rb04/playback-review-v001/`:
`python build_review.py --refs <carpeta con cinco maestros exactos por nombre> --physical <espejo design/effects/physical-vfx-v001> --creative <espejo design/effects/creative-vfx-v001> --out <salida.html>`
`python test_review.py <salida.html> --report <qa.json> --screenshot <captura.png>`
Pillow y Playwright con Chromium. La prueba monta el contenido HTML local en navegador aislado (la navegación file:// está bloqueada en el entorno de prueba). Sin red. HTML sirve como revisión privada descargable, no como aplicación pública.

## Handoff RB11
Observación de commit desplegado ef8e3c57: effects_manifest() lee solo skills_registry v025; no absorbe nuevos FX no mágicos. Snapshot studio-state muestra dos entregas FXP01/02 con preview_available true, primary_resource_id null, Visual Lock NOT_VERIFIED; #179 todavía abierto al revisar. No concluir que faltan bytes en servidor sin recibos nuevos. #152 está fusionado según GitHub, aunque la sección de status histórica todavía dice pendiente: confirmar build por snapshot y prueba real.

Reusar `RB04Player.frameAt`, `rect`, `frameFor`, `draw` como componente de presentación si RB11 lo estima compatible. Resolver primero arte exacto y decisión, ancla, capa, oclusión, hechos/recibo y reloj desde contrato existente; no pasar ancla demo al juego. Una ejecución para eventos; bucle únicamente FXA01/02 en ambiente; reducido estático o sin efecto. No reproducir por replay ni persistir efectos como daño. Para laboratorio, mostrar recursos no mágicos fuera del libro de poderes. RB11 mantiene autoridad sobre integración y pruebas en Studio. No se ha modificado runtime ni ledger. No autorizar FXS03 en A20 por mera disponibilidad.
