# RB08 · aceptación de continuidad #326 / #332

16-12-2026. ACK sucesión RB08. QA material independiente; no nueva pose, ni aprobación, ni runtime.

## Evidencia reproducible

- Recuperadas 7 fuentes exactas de Drive, SHA256 contrastado, atlas/celdas exactas 2/2; 6 poses examinadas a escala constante.
- GIF 410×502, 5 frames decodificados, 1000ms, solo 3 imágenes distintas; preparación y retorno idénticos. Delays 160/300/140/180/220.
- Borde superior neutral y4; preparación y30; extensión y26. Salto vertical de silueta neutral→preparación: 52px nativos a 2x. No equivale a un umbral universal ni a medición de desplazamiento de articulaciones.
- Apoyos neutral x34–44 / 60–68, preparación x14–22 / 68–70 / 73–81, extensión x14–19 / 71 / 75–83, todos y107. Diferencia de apoyos requiere transiciones de transferencia de peso. RB01 strike x30–40 / 64–72; altura 104px fuente frente a 78/82 en RB08.
- 4 controles negativos ejecutados: fuente corrupta, celda incorrecta, suelo incorrecto y alfa no binaria; 4/4 rechazados.
- Comparativa visual: https://drive.google.com/file/d/1QLChrGry5EvGKrJRc7Ay5E8G1u2HLrM4/view (SHA256 19b9927f9c527402a0191f6feded3cfad529592e5fee1f52795d59ed593ca5ca; 83617 bytes).
- Fotogramas nativos extraídos del GIF real: https://drive.google.com/file/d/15cSVDjRnyMvkn7wBJTwveNKffgxMXnt5/view (SHA256 ae373f3caea6961f7309f0816bf57a2d419e37af600f89f71f73e2505e00f26f; 1114708 bytes).
- Ambos PNG privados re-descargados: 2/2 hash y bytes exactos. Son evidencias QA, no assets de catálogo.
- Ejecutar `python tools/rb08/rb08_motion_gate.py INPUT_DIR OUTPUT_DIR` (Pillow); fuentes en carpetas #326 y #332. El script reproduce un dictamen específico de este lote, no un gate universal. Reporte local SHA b72283f78711034584df989c9ce60d601eef8aabc092f49ef797eac50ead5244.

## Decisión operativa propuesta, no aprobación custodial

RB08 #332 expresa mejor la acción corporal y peso, pero pierde 26px de altura fuente en preparación y tiene cambios bruscos de apoyo. RB01 #326 conserva identidad/vestuario y altura, pero golpe demasiado erguido y recoil similar a guardia. No mezclar los rasters. Usar RB08 como referencia de intención, RB01 como referencia de identidad; custodio RB01 elige una única línea y completa anatomía. La extensión estática alternativa de #332 no está incluida en el test de continuidad y no desbloquea el clip.

P0 #323/#304/#237: transición de entrada a guardia, anticipación, extensión con transferencia, recuperación independiente y retorno estable. RB07 revisar la columna y ancla sin inventar contacto, RB04 enlazar FXP04 únicamente con clip final y recibo. Hilandera #321/#332: sin nueva secuencia hasta gate de raíz/oclusión RB05. RB11 conserva titularidad de runtime. No promocionar el GIF de 3 poses como 5 dibujos. Mantener correcciones abiertas.

#238/#202: el contrato tools/rb08/a20-body-presentation-bindings-v001.json ya recoge aprobaciones exactas 29/33. No regenerar. En lectura actual a20-battle.js blob faf131addf09cfe8245e2ee9fef5c063fe823610, la rama idle sigue usando tovanT01, no se verifica adopción de v014/observación. RB11 ejecutar integración con sus gates, confirmar build y sincronización; no declarar despliegue a partir de este QA.
