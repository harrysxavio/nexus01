# RB-MAP-03.04 — Valle de las Mil Linternas v001
Estado: dirección artística aprobada por propietario, QA digital parcial aprobado, sin validación física. Nodo estable linternas.
## Identidad y geografía
Refugio neutral de la Encrucijada de Eldrath. Aldea ribereña con casas de piedra y madera, huertos, terrazas y plaza transitable. Conexiones directas según el grafo: Puente de la Memoria, Campamento de los Viajeros, Vado de las Piedras Blancas, Atalaya del Susurro y Cripta de los Ancestrales. Atalaya y cripta no se revelan antes de su descubrimiento. El puente local de la imagen es un puente de la aldea, no el nodo Puente de la Memoria. Los canales antiguos y estructuras erosionadas integran la vida diaria, sin que los Raiders conozcan el origen tecnológico.
## Historia, cultura y juego
Las familias encienden faroles de papel para recordar a los viajeros que encontraron refugio y a quienes esperan su regreso. Lugar de hospitalidad entre pueblos, de descanso, alimento y curación según catálogo. La festividad, encuentros, conversaciones y comercio narrativo son posibilidades sujetas a eventos y reglas autorizadas; no añadir servicio trade al grafo sin revisión. Mantener los hechos de PILOT_V010 y las aventuras de RB03; no sustituir sus NPC ni imponer apariciones. Actividades: descansar, conversar, observar, comer, participar en acontecimientos. Texto visible candidato: «Al caer la noche, el valle encendía una luz por cada viajero que aún buscaba el camino a casa.» Audio candidato: río, viento, campanas suaves y conversación distante. Efectos: faroles, reflejos, agua y bruma en capas separadas en producción final.
## Arte y continuidad
Máster diurno independiente 1132×1389, pixel art detallado de fantasía épica, vegetación abundante, piedra cálida, sombras frías, faroles ámbar, canales y vestigios asimilados. No incluir HUD ni protagonistas en fondos. Noche generada mediante iluminación fría y fuentes cálidas localizadas sobre los mismos píxeles del máster diurno: sin deformar, mover o redibujar geometría. Ambos se recortan y escalan con la misma transformación. No es una segunda pintura independiente ni iluminación física; requiere revisión estética. La generación alternativa tipo infografía se descartó. El pavimento inferior es un plano candidato de marcha; anclas y colisiones pendientes de validar con sprites oficiales de RB01.
## QA realizado
| Prueba | Resultado | Evidencia |
|---|---|---|
| PNG día/noche 410×502 RGB | Pasa | Aserciones de dimensiones y modo |
| RGB565 LE 411640 bytes cada uno | Pasa | Conversión y lectura de palabras de 16 bits iguales a las esperadas |
| Geometría día/noche | Pasa por construcción | Iluminación por píxel y misma transformación, desplazamiento geométrico 0 px; no detección de colisiones ni medición visual independiente |
| Consistencia con 3 escenarios anteriores | Comparación preparada; aprobación artística registrada | Lámina a escala nativa |
| Vista día/noche y GIF | Generados | Previews HUD provisional, GIF alternante sin movimiento de cámara |
| Integridad ZIP | Pasa | testzip sin errores; SHA-256 de archivos en manifest.json |
| Escala y anclas RB01 | Pendiente | No se integró un sprite no autorizado |
| Panel físico y formato del controlador | Pendiente | No se ejecutó firmware ni se midieron RAM, FPS, consumo o endianness del panel |
## Transferencia
Drive design/environments/linternas/: RB_MAP_03_04_Linternas.zip incluye masters, PNG nativos, dos RGB565 LE, previews, GIF, comparaciones, LEEME, script comentado, qa.json y manifest.json. Ocho archivos individuales publicados contando ZIP, fondos, previews, comparaciones y GIF. Verificados por listado; SHA remoto no medido. GitHub conserva documentación y lógica, no binarios. No publicar IDs privados de Drive. No implica aprobación artística ni firmware.
