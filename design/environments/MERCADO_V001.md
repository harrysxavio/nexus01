# RB-MAP-03.07 — Mercado de la Encrucijada v001
Nodo mercado. Estado: dirección visual aprobada por propietario; QA completo pendiente. Región Encrucijada de Eldrath.
## Identidad y geografía
Plaza comercial urbana de piedra, puestos con toldos de colores, artesanos, viviendas y molino visible en las colinas. Los materiales antiguos se reutilizan en las terrazas y pavimento; no confirmar su función original. Diferenciar de bosques, cascadas y aros monumentales. Conexiones del grafo: posada, cruce y santuario. El arco del fondo es acceso local, no destino nuevo.
Servicios trade y food; actividades candidatas de intercambio de equipo/provisiones, compra de alimentos, rumores, conversaciones y encargos narrativos. NPC y eventos según RB03, sin introducir identidades ni misiones definitivas. Sonido candidato: voces, telas al viento, herramientas, pasos; noche con menos actividad. Efectos futuros: faroles, sombras y movimiento de toldos. No incorporar aeronaves, tecnología activa nueva ni elementos de otras propuestas no aprobadas.
Texto visible candidato: «Los caminos de Eldrath parecían cruzarse otra vez entre los puestos del mercado.»
## Arte y QA
Pareja de paisajes recortados de una lámina generativa: día (4,3,596,692), noche (603,3,1195,692), máster recortado 592×689 cada uno. Sin marcos ni texto de la lámina. Recorte centrado proporcional y resize a 410×502. No es máster independiente de alta resolución. No utilizar como evidencia las marcas de validación impresas en la lámina. La plaza inferior es zona de marcha candidata; anclas/colisiones pendientes con sprite aprobado. Preview HUD independiente y provisional.
- PNG RGB 410×502: pasa.
- RGB565 LE 411640 bytes por variante: pasa tamaño y lectura de vuelta.
- ZIP: testzip correcto; manifiesto de hashes incluido.
- Geometría: comparación de gradientes por correlación de parches, seis puntos exploratorios con desplazamientos estimados 0, 1, 1, 1, 2 y 1 px, correlaciones 0.489–0.750. No constituyen validación de anclas ni garantizan correspondencia global; pendiente registro manual/colisiones y escala RB01. No afirmar 0 px.
- Aprobación artística registrada; hardware, memoria, endianness real e iluminación de sprites pendientes.
## Transferencia
Drive design/environments/mercado/. RB_MAP_03_07_Mercado.zip y seis vistas individuales (día/noche PNG, preview día/noche, comparación y GIF alternante). ZIP incluye recortes fuente, fondos nativos, RGB565, previews, comparaciones, qa.json, LEEME y manifiesto local. Verificado por listado; SHA remoto no medido. No publicar identificadores privados. No modificar firmware.