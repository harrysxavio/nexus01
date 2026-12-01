# RB-MAP-03 — Cartografía regional y estándar de escenarios v001
Fecha: 2026-11-30 (Chile). Preproducción: no implementación de firmware/backend.
## Arte regional
Se produjo una carta vectorial de autor independiente que representa los 12 nodos y las 18 rutas del grafo eldrath-graph-v001.json. Coordenadas normalizadas del grafo transformadas a lienzo, numeración estable, leyenda, símbolos diferenciados y rutas de riesgo alto discontinuas. Relieve, río y vegetación son ilustrativos, no distancias físicas ni colisiones. Este es un boceto cartográfico funcional, no la pintura regional final ni mapa inicial del Raider. Dos conceptos generativos compuestos mostraron errores de nombres/topología/estado: se descartan como recurso oficial. No usar sprites ni mockups de esas láminas como arte autorizado.
## Manifiesto de transferencia a Drive
Ruta relativa design/maps/; binarios no comprometidos en GitHub y no publicar IDs privados de Drive.
| Archivo | Bytes locales | SHA-256 local | Estado |
|---|---:|---|---|
| eldrath-author-map-v001.png | 458282 | 6c835e4d0e1b2f08ddb600472c9f35c35021e397841059dfc2bd714d72f10da0 | Transferido y verificado por listado |
| eldrath-author-map-v001.svg | 51445 | 4031f8d9e1677ed812f1670e4697f885f0af53043a8500cd859a27bdb7fcf431 | Transferido y verificado por listado |
SHA remoto no comprobado. QA local: XML válido, 12 elementos data-node, 18 data-edge, inspección visual del borrador, leyenda completa. No validado en dispositivo.
## Escenario local: estándar candidato
Mantener la pintura fantástica de la cartografía, con naturaleza dominante, arquitectura Raider viva, vestigios integrados y fenómenos raros. Evitar interfaces, números, textos, protagonistas, armas, efectos o partículas incrustados en los fondos. No cambiar proporciones ni escala de sprites RB01; el personaje debe poder caminar, descansar, leer y meditar según assets aprobados. Respetar cámara y orientación del sprite; no imponer pixel art si contradice ART_BIBLE_V013.
Lienzo de referencia: resolución física 410 x 502; master 820 x 1004 opcional para edición. Probar máscara real y zonas seguras en placa. Composición candidata: 0–90 px cielo y espacio HUD; 90–285 px fondo y monumentos; 285–410 px plano transitable con ancla de pies inicial y=380, x=205; 410–502 px acciones/diálogo paginado. Valores sujetos a QA de escala y recorte, no forzar todas las escenas si perspectiva lo impide. El personaje se coloca por ancla de pies y escala aprobada, no por altura de pose. Fondo lejano, plano transitable, primer plano opcional de oclusión, actores y efectos en capas; si memoria limita, fusionar capas estáticas.
Cada localización requiere: identificador igual al grafo, fondos diurno y nocturno obligatorios, máscara/intervalos transitables, anclas de entrada/salida y actividad, zonas de oclusión opcionales, paleta, efectos ambientales permitidos y descripción visible sin spoilers. Los estados noche/lluvia se construyen primero con capas reutilizables. Máster sin UI; exportación adaptada a hardware. RGB565 410*502*2 = 411640 bytes por fondo sin compresión; dos buffers = 823280 bytes solo de píxeles. MicroSD no equivale a RAM; medir carga, RAM libre, FPS, consumo y decodificación antes de definir formato final. Ninguna cifra de rendimiento validada.
## Orden de producción candidato
1. posada: descanso, comida, lectura; puerta y farol; vestigio estructural discreto.
2. puente: viaje, evento, riesgo, cooperación; arco ancestral y luces; suelo caminable y acceso.
3. bruma: llegada, clima, conversación, viaje; camino, refugio y señales.
4. linternas: descanso, conversación, festividad; aldea cálida, faroles.
5. bosque: recolección y meditación; costillas cubiertas de vegetación, no revelar origen.
6. cruce, mercado, vado, campamento, santuario, cripta, atalaya según capítulos. Mantener servicios y rutas del grafo.
## Criterios de aceptación
Revisión estética humana; fondo sin personajes; continuidad entre escenas; anclas consistentes con Tovan; espacio para otros Raiders; interfaz legible 410x502; sin secretos visibles al inicio; estado de ruta gobernado por JSON y motor, no por píxeles de mapa. Evitar daño por ausencia. No implementar firmware ni IA hasta autorización. Pendientes: pintura regional final, fondos oficiales, prueba de recorte y escala con sprite aprobado, prototipo de navegación y benchmark hardware.

## Norma vigente
[Norma obligatoria de producción y QA visual](ENVIRONMENT_VISUAL_QA_STANDARD_V001.md). Prevalece sobre cualquier opcionalidad anterior de día/noche.
