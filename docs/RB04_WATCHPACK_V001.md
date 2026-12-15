# RB04 — WatchPack v001 (candidato de reproducción para reloj)

## Objetivo
Formato derivado de los doce FX de #174 y #179, para acceso aleatorio por fotograma desde almacenamiento y decodificación sin reservar un atlas RGBA completo. No reemplaza PNG, manifiestos, arte, motor, reglas, poderes ni decisiones. #184 sigue siendo el reproductor web de referencia. Se preserva RGBA8888 recto, incluyendo RGB oculto bajo alfa cero, sin cuantización ni reescalado.

## Entrega y medición
- 12 recursos, 177 fotogramas, dos manifiestos y doce atlas verificados por SHA-256 antes de construir.
- PNG originales: 367.130 bytes; todos los fotogramas RGBA completos sin compresión: 6.139.392 bytes; rectángulos recortados RGBA: 2.175.328 bytes; payload WatchPack: 539.202 bytes; índice JSON: 46.951 bytes; total runtime en disco: 586.153 bytes.
- El pack completo es aproximadamente 59,7% mayor que los PNG comprimidos; no venderlo como ahorro de almacenamiento. A cambio, permite seek directo por fotograma y decodificación acotada. No se midió un decodificador PNG streaming comparable, ni velocidad de SD/ESP32.
- Mayor cuadro RGBA completo: 71.680 bytes; mayor recorte: 47.120 bytes; mayor payload individual: 10.358 bytes. Mayor suma real de entrada y salida del mismo cuadro: 48.794 bytes. Reservar 57.478 bytes si se usan dos buffers independientes con máximos globales; excluye índice, stack, driver, composición, LVGL y otros gastos. No es medición de heap total ni garantía de FPS.
- C99 independiente, sin malloc ni zlib requerido para el codec. Compilado en host con -Wall -Wextra -Werror. 177/177 reconstrucciones RGBA exactas en orden aleatorio; 10 streams inválidos rechazados sin escrituras. SHA global, CRC por fotograma, offsets, dimensiones, pivotes y timing verificados. No se probó firmware ni hardware.
- Drive `design/effects/watchpack-v001/`: 8 archivos, tamaños y SHA cotejados con metadata remota. Payload privado `watchpack.bin`, SHA-256 0fca9523c05f151a2b82475f76c536d8e1d2c9e94f3794118932c4fa88f35d13; índice SHA-256 ee942cdffbbe6d8cffc6c04614f845839f3b2e212d95f9c76dd48cea5b0337f9. No binarios artísticos en GitHub. No se afirma lectura remota completa del payload.
- Evidencias en `tools/rb04/watchpack-v001/watchpack-qa.json` y `native-qa.json`.

## Contrato de consumo propuesto
Índice `watchpack-index.json` enumera cada cuadro: índice, duración ms, rectángulo [x,y,w,h], desplazamiento del pivote, offset/longitud, codec, decoded_bytes, CRC32 del payload y SHA256 del cuadro completo. El rectángulo recorta solo filas/columnas donde los cuatro canales sean cero; en ausencia de bytes no cero usa codec empty. Los offsets son absolutos respecto de watchpack.bin. Datos RGBA en orden fila-columna, 4 bytes por píxel. raw contiene el rectángulo íntegro; zrle16 usa token LE uint16, bit15=run de píxeles 00000000, bits0–14=count en píxeles, nunca cero; para bit15=0 siguen count*4 bytes literales. No se necesita estado del fotograma anterior. El decodificador recibe buffers no superpuestos; antes de llamarlo el consumidor debe comprobar SHA del pack, tamaño, límites/overflow, coherencia del índice, CRC del cuadro y capacidad de salida. En error omitir VFX sin alterar juego. Dibujar en ancla real + draw_offset, respetando capas/oclusión/viewport y alfa. No usar anclas ilustrativas. No se entrega adaptador de LVGL ni selector de eventos.

## Reproducción
Desde `tools/rb04/watchpack-v001/`, con Python Pillow, NumPy y compilador C host:
```sh
python build_watchpack.py --physical <espejo-fisicos> --creative <espejo-creativos> --out <directorio-salida>
python test_watchpack.py --physical <espejo-fisicos> --creative <espejo-creativos> --pack <directorio-salida>
```
Las fuentes C/H permanecen junto al script de prueba. Los manifiestos están fijados por SHA, los maestros no se editan. El índice se puede regenerar. Arte aprobado y gráficos mágicos no forman parte de este pack.

## Handoff RB10/RB11
Estado actual consultado: #174, #179, #184 fusionados; studio-state registra los 12 como candidatos con preview disponible e integrated=false; sin solicitudes RB04. Esto no confirma playback en partida. RB11 puede evaluar el pack como alternativa a PNG para ESP32, comparar tiempos SD, memoria real, FPS y consumo, y conservar PNG si resulta mejor. RB06/RB07/RB08 conservan hechos, bindings y sincronía; no se habilita FXS03 por existir. Prioridad jugable actual sigue siendo usar los efectos ya entregados, no bloquear quest por optimización opcional. No modificar Studio, firmware o ledger desde este PR.
