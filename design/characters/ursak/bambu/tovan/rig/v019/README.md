# Rig técnico v0.19 — Tovan
Fuente aprobada v0.14 96×112 RGBA, bounding box (16,4,74,108), pivote de suelo (48,108), vista tres cuartos derecha. Se recortaron 15 piezas exclusivas; torso residual, capa, cabeza, dos brazos en tres segmentos y dos piernas en tres segmentos. Hay una capa adicional aproximada de relleno de torso oculto. Los pivotes se estimaron manualmente. La reconstrucción neutral conserva exactamente los píxeles visibles. El solucionador FK prueba 14 conexiones en 100 combinaciones deterministas de rotaciones (1400 comparaciones); no cambia longitudes matemáticas. La prueba de gesto de brazo usa ocho frames, no representa comer/beber terminados. El renderer de pose general rechaza recorte fuera de celda. No se verificaron límites anatómicos de las rotaciones aleatorias ni visualmente las 100 poses. No declarar identidad anatómica garantizada para piezas ocultas, posturas sentadas ni otras vistas.

## Archivos en Drive
Ruta: design/characters/ursak/bambu/tovan/rig/v019/
ZIP RUNE-BOY_v019_rig_tecnico.zip, 31 entradas organizadas desde raíz del repo, 294170 bytes, SHA256 local 8dc8dfee59a3b9c483e071c6b70007b2078c054914a2ad063075240bf1ece19a; incluye piezas PNG, código Python, dos poses JSON, metadatos y QA. ZIP verificado CRC local. Además cuatro archivos individuales: rig-parts-review.png (39308), arm-reach-test.gif (150024), rig.json (5242), qa.json (432). Los cinco objetos Drive fueron verificados por nombre y tamaño, sin hash remoto. No hay binarios de este lote en GitHub. Extraer ZIP en raíz del clon, no dentro de v019 (rutas ya incluidas). Los archivos de revisión son técnicos; no se incorporan a sprites de juego.
## Reproducir
Python 3.10+ y Pillow; desde carpeta del rig ejecutar:
```sh
# Reconstruir piezas y prueba desde la referencia incluida.
python build_rig.py --base reference-base-v014.png --out .
# Resolver y renderizar una pose de prueba.
python pose_rig.py --rig-dir . --pose poses/arm-reach.json --out pose-reach.png
```
## Bloqueos
Faltan superficies ocultas, capas solapadas de articulaciones, manos de agarre, variantes faciales, ropa deformable y vistas adicionales según necesidad. Completar primero G-R2/G-R3 de docs/CHARACTER_RIG_STANDARD.md; no repetir generación libre de cuerpo completo. El lote de comida/bebida/transición aún no está producido.