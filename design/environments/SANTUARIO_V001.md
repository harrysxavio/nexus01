# RB-MAP-03.10 — Santuario de los Ecos v001
ID santuario. Estado: piloto histórico sustituido por [v002 aprobada](SANTUARIO_V002.md); QA de exportación realizado; sin validación en placa.
## Identidad, historia y geografía
Recinto elevado de estudio y contemplación de la Encrucijada de Eldrath. Biblioteca monástica en piedra y madera, estantes, libros, instrumentos de observación, mesa de lectura, vitrales y un espacio de contemplación al fondo. Es una institución viva de los Raiders, no la interfaz del Guía Arcano. Los eruditos conservan crónicas y comparan patrones de inscripciones; algunas paredes devuelven ecos difíciles de explicar. Su origen tecnológico o mágico no se confirma. Los motivos arbóreos y los materiales mantienen la identidad regional; interior cerrado y arquitectura vertical distinguen este lugar de caminos, bosques y plazas.
Conexiones según grafo: Mercado de la Encrucijada, Cripta de los Ancestrales y Puente de la Memoria. La cripta no se revela antes de su descubrimiento. El interior es una escena local; no representa directamente todas las salidas. Transiciones de acceso y exterior por diseñar.
## Jugabilidad y narrativa
Servicio study; actividades candidatas: leer, comparar hallazgos, consultar crónicas, meditar y conversar con estudiosos. No añadir servicios ni habilidades automáticamente. NPC, misiones y consecuencias coordinados con RB03; no establecer secretos ni eventos definitivos sin canon. Texto visible candidato: «Los libros guardaban lo que los viajeros habían visto; las paredes, aquello que todavía no sabían explicar.» Audio candidato: páginas, pasos sobre piedra, viento tenue y velas. Efectos futuros: iluminación de faroles y partículas de polvo, separados si se animan.
## Arte y QA
Máster independiente diurno RGB 1132×1389. La generación nocturna devolvió una lámina ajena al fondo y se descartó. Noche piloto derivada mediante ambiente frío y campos cálidos localizados en las fuentes existentes, sin deformaciones. La luz residual de vitrales y su proyección requieren revisión artística. No es una repintura nocturna completa. Ambos exportados mediante el mismo recorte proporcional a 410×502. Suelo central candidato de marcha; escalones, mesas, sillas, cofres y estanterías son obstáculos candidatos, no colisiones verificadas. No insertar HUD ni actores en los fondos.
- PNG RGB 410×502: pasa.
- RGB565 LE 411640 bytes por variante: pasa tamaño y lectura de vuelta.
- Geometría día/noche: desplazamiento espacial 0 px por construcción; no equivale a validación de anclas.
- ZIP: testzip sin errores; tamaños y hashes SHA-256 locales en manifiesto.
- Comparación día/noche, GIF y comparación nativa con Posada, Puente y Campamento creadas.
- Pendientes: aprobación artística, preview con HUD, integración del sprite oficial RB01, anclas/colisiones, prueba física, endianness real del controlador y rendimiento.
## Transferencia
Drive design/environments/santuario/: RB_MAP_03_10_Santuario.zip (11187525 bytes) contiene másters, PNG, RGB565, comparación, GIF, script comentado reproducible, QA JSON, manifiesto y LEEME. Seis archivos individuales contando ZIP, fondos y comparaciones; verificados por listado. No se midió SHA remoto. Sin cambios de firmware. Aplicar ENVIRONMENT_VISUAL_QA_STANDARD_V001.
