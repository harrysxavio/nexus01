# RB-MAP-03.09 — Campamento de los Viajeros v001
ID campamento. Estado: dirección artística aprobada por propietario, QA de exportación parcial realizado; no validado en placa.
## Geografía, cultura y juego
Claro forestal protegido próximo al río, tiendas de lona, fogata central con olla, troncos para sentarse, provisiones y piedras ancestrales reutilizadas. Conexiones del grafo: Vado de las Piedras Blancas y Valle de las Mil Linternas. Servicio rest. Refugio de viajeros; actividades candidatas: descanso, lectura, meditación, conversación y compartir historias. Cocinar provisiones propias si las reglas lo permiten, no añadir servicio food al grafo sin autorización. NPC y eventos coordinados con RB03. Los Raiders desconocen el propósito original de las piedras; no confirmar hipótesis. Audio candidato: fuego, hojas, corriente, insectos. Efectos futuros separados: llama, humo, reflejos. No repetir aros, cascadas monumentales ni fondos de ciudades.
Texto visible candidato: «Alrededor del fuego, el camino parecía detenerse por un momento.»
## Arte y QA
Máster diurno 1132×1389, elegido entre dos conceptos de campamento, sin UI ni actores. Generaciones posteriores de noche devolvieron láminas del vado y se descartaron. Noche piloto derivada con campo ambiental frío y tres fuentes cálidas localizadas sobre los mismos píxeles del día; no hay desplazamiento espacial. No es una repintura nocturna completa; revisar luz residual diurna. Transformación proporcional idéntica a 410×502. Fogata estática en fondo piloto, requiere separación si se anima. Zona transitable candidata: claro inferior; no caminar sobre fogata, troncos, tiendas ni agua. Anclas y colisiones pendientes con sprites RB01.
- PNG RGB 410×502: pasa.
- RGB565 LE 411640 bytes por variante y lectura de vuelta: pasa.
- Geometría: identidad por construcción, no validación de colisiones.
- ZIP: testzip correcto; manifiesto de tamaños y SHA-256 locales.
- Comparación a resolución nativa y GIF alternante generados; falta lámina con otras localizaciones, preview con HUD y sprite oficial, prueba física; aprobación artística registrada.
## Transferencia
Drive design/environments/campamento/: ZIP con másters día/noche, PNG nativos, RGB565, comparación, GIF, LEEME, qa.json, manifiesto. Cinco archivos individuales contando ZIP, fondos y comparaciones, verificados por listado. Sin hash remoto ni firmware. Aplicar ENVIRONMENT_VISUAL_QA_STANDARD_V001.
