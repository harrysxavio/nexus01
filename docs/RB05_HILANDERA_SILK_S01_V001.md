# RB05 — Hilandera: capa independiente de seda S01 v001

Solicitud #90 / issue #251. Dictamen RB08 #286 solicita hilo/ancla de suspensión, uniones y clave de extensión. No se alteran S01, S02, K0 ni el maestro. Se entrega exclusivamente una capa estática, no el descenso animado. Mantener bloqueos #269/#281.

## Fuentes verificadas

- Cámara C autorizada 410×502, SHA 023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd.
- S01 candidata 224×192 RGBA, SHA c2fe7ada2ef38245c2646ce5e1cbb524f0da288db83738c3c5cd1b3df13dbfc4; top-left nominal (182,80), sin alterar ningún píxel.
- T01 atlas SHA fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426, F0 96×112, nearest 2×, (8,58).
- Composición CONTEXTO v004, manifest-mvp-a20-v001.json. No HUD real ni captura runtime.

## Capa y método reproducible

Canvas RGBA transparente 410×502. Con Pillow ImageDraw, línea vertical de un píxel en x322, y73..124 inclusivo, RGBA (185,166,147,235). Sombra adyacente x323, y74..124, (93,83,89,186). Destellos discretos x322, y79..123 paso7, (223,211,189,245). Dos píxeles de nudo: (321,74) (169,148,132,210) y (323,73) (211,190,164,225). Guardar PNG optimize=True. Componer background → seda → S01 → T01, export RGB optimize=True. La raíz propuesta (322,73) cae sobre la telaraña visible existente. Extremo (322,124) bajo alfa255 del abdomen; oclusión, no identificación anatómica de hileras. No se usa el pivote de suelo como ancla de suspensión. Paleta de seda marfil apagada elegida para lectura sin competir con escenario; decisión candidata, no canon.

105 píxeles con alfa no nula: 61 visibles, 44 ocluidos por S01. Bbox exclusivo [321,73,324,125). Cero solape de capa con alfa de Tovan. Comparación de la composición con/sin hilo: 61 píxeles cambian, exclusivamente en seda visible; cero cambios en píxeles opacos del actor. Los dos PNG descargados nuevamente de Drive, SHA y bytes exactos, dimensiones decodificadas 410×502.

| Archivo | Bytes | SHA256 | Modo |
|---|---:|---|---|
| hilandera-silk-s01-layer-v001.png | 1048 | 663c02f2d9bf134fccc63e2a50430eedc93951e787b948125b5bfda2ac7aff38 | RGBA |
| hilandera-silk-s01-context-v001.png | 416886 | e1a4f5389810e5e4c18174cac121bbced8d581e4797e10fb00f89a7e11ddf112 | RGB |

## Recepción y estado de Maela

#295 fusionado, Codex sin hallazgos. Re-descargados los cuatro PNG publicados y comprobados en esta sesión: maestro SHA 58e5512662838be66d7ecdc0771c1df4315fd47c326d251765d1813ae42044e7 (1010852 B), alpha SHA 2e54dad9abeb28c830983c8fb6ed892951e8ba083c8fa1f1b2b10553d4e91ac4 (29806 B), comparativa SHA 4355782f3462881df4f34842a0d90dc45cd981e759fd861db33d08f75c00069d (363327 B), contexto SHA 1f996ae3227da0bc44509a3a1a49de63c14279ec4d692a57a101cdd09ddab14c (297487 B). Dimensiones coinciden 887×887, 128×128, 920×650, 410×502. Proyección studio-state 0fbbd21f1cf2711efd6e5830c430ac3292056d85: S02 y Maela sorpresa v001 registrados, preview_available=false, Visual Lock NOT_VERIFIED, aprobación pending, integrated=false; no duplicarlos, RB11 debe sincronizar binarios exactos. No nuevo dictamen artístico de Maela localizado.

## Próximo gate

RB07/RB08: revisar visibilidad, raíz y conexión ocluida en cámara C; no confundir composición con apoyo ni con spinneret confirmado. Mantener capa detrás del actor; si cambia cámara/pose, revisar anclajes y geometría antes de interpolar. Continúan pendientes uniones de S01 y S02 y clave de extensión. RB11 recibir solo como evidencia, no presentar como arte listo ni activar runtime. Sin nueva secuencia, ataque, timing, integración, aprobación o cierre #90/#94.
