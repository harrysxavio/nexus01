# Pixel Night — especificación maestra de marcha lateral 4×4
**Versión 1.0 · 19-12-2026 · Animación bípeda, vista de perfil, desplazamiento horizontal**

## 1. Propósito y alcance
Crear una caminata reutilizable para personajes bípedos humanoides (exploradores, guerreros, NPC, criaturas antropomorfas). El resultado debe ser una secuencia física y visual coherente, no dieciséis ilustraciones independientes. No hay vista frontal, dorsal, diagonal, rotación de cámara ni desplazamiento vertical de navegación. «Delante» y «detrás» se refieren al sentido de la marcha, no a vistas de cámara. El personaje puede subir o bajar unos píxeles por la transferencia de peso.

**Decisión de diseño:** el atlas maestro tiene 16 fotogramas de un ciclo completo mirando a la derecha; el motor reproduce el mismo orden al caminar a la izquierda y refleja horizontalmente el arte cuando corresponda. Las filas no son direcciones. Si el requisito del motor es guardar ambas direcciones en un único 4×4, existe una variante de 8+8 en §11; no confundir formatos.

## 2. Lectura crítica de la imagen suministrada
La referencia muestra una guerrera de perfil/tres cuartos lateral, con la mirada hacia la derecha en las dieciséis celdas, espada baja, mechones y bufanda proyectados atrás, torso ligeramente inclinado, piernas separadas o superpuestas y variaciones en brazos y botas. Sirve para estudiar silueta, consistencia de vestuario, amplitud de zancada y capas. No se debe copiar automáticamente la geometría de cada pose:
- No hay numeración, marcas de contacto, pivotes ni distinción anatómica de las extremidades, por lo que el orden temporal exacto y la alternancia derecha/izquierda no son verificables solo por la lámina.
- Algunas celdas visualmente similares repiten zancadas abiertas; otras muestran piernas cruzadas y levantadas. Eso no acredita por sí solo continuidad entre cada par de cuadros ni entre el último y el primero.
- La espada oculta segmentos de muslo/mano, su inclinación y extremo aparente cambian; un accesorio rígido debe conservar longitud y unión a la empuñadura, salvo cambios de perspectiva deliberados.
- La línea de contacto de las botas y altura de la cabeza se deben medir con respecto a un suelo común, no con respecto a la caja recortada de cada dibujo.
- La imagen no es captura de movimiento. Los datos articulares de esta guía son una propuesta nueva, original y reproducible, no una extracción exacta del sprite.

## 3. Sistema espacial y nomenclatura
- X positivo hacia la derecha de pantalla; Y positivo hacia abajo; origen (0,0) en el pivote fijo del suelo.
- D = derecha anatómica del personaje, I = izquierda anatómica. En perfil derecho elegido, D es la extremidad cercana a cámara; I, la lejana. No renombrarlas al pasar una pierna delante de otra.
- Puntos a controlar: centro de cabeza, cuello, hombros, codos, muñecas, manos, pelvis/caderas, rodillas, tobillos, talones y puntas. El JSON simplifica ambos hombros y caderas a un pivote compartido de perfil, distinguiendo las cadenas articulares. Cuello y mano se infieren de la cadena; no son bisagras separadas en el JSON.
- El perfil puede ser ligeramente tres cuartos, pero mantener ese ángulo exacto en las 16 poses. La nariz, pecho, rodillas y punteras apuntan al sentido de avance.
- Un ciclo = dos pasos completos, desde contacto de D hasta el siguiente contacto de D. No contiene 16 pasos: contiene 16 muestras temporales.

## 4. Biomecánica simplificada que obliga la coherencia
Las principales poses de animación son contacto, descenso/carga, cruce y elevación/impulso. En marcha normal hay intervalos de doble apoyo y un pie permanece apoyado mientras el otro oscila; como referencia aproximada, cada pie está en apoyo 60% del ciclo y en oscilación 40%. Esta plantilla discretiza esa relación en 10/16 (62,5%) y 6/16 (37,5%).

### Piernas y pies
1. Contacto: el talón adelantado recibe peso, pie con punta ligeramente elevada; el pie posterior continúa sobre la punta.
2. Carga: flexionar la rodilla de apoyo, descender pelvis, plantar la suela. No estirar el muslo ni acortar tibia.
3. Apoyo medio: el cuerpo se desplaza sobre pie apoyado, mientras la pierna contraria se despega y avanza. La rodilla oscilante flexiona para que el pie pase sin rozar suelo.
4. Elevación e impulso: talón del pie de apoyo sube, la punta permanece anclada; la pelvis llega cerca de su altura máxima; la pierna oscilante extiende suavemente hacia el próximo contacto.
5. Preparar contacto: adelantar talón de la pierna oscilante, evitar hiperextensión de rodilla; transferencia de peso al nuevo pie al siguiente cuadro.

**Reglas:** no invertir la flexión de rodilla, no cambiar la identidad de las piernas por ocultamiento, no hacer que las botas patinen en coordenadas de mundo. Ningún cuadro debe tener ambos pies en el aire (eso sería carrera/salto).

### Brazos, manos, codos
- Braceo contralateral: pie D delante implica brazo I delante y brazo D detrás; pie I delante implica brazo D delante y brazo I detrás.
- El hombro es el origen del arco del brazo. El codo flexiona con moderación y la muñeca sigue el antebrazo sin quebrarse. No mover la mano sola dejando el codo fijo.
- En el cruce, ambos brazos pasan cerca del torso; la inversión del balanceo es gradual, no instantánea.
- Brazos de referencia: longitud de brazo 20, antebrazo 19 unidades. La amplitud de hombro de la plantilla es aproximadamente ±29°. Flexión secundaria orientativa de antebrazo 17–27°. Son valores de arte ajustables, no prescripción anatómica universal.
- Mano con arma/farol: reducir braceo de la mano ocupada, mantener el agarre y compensar con el brazo libre. No intercambiar objeto de mano a mitad de ciclo sin acción explícita. Rotar accesorio como objeto rígido alrededor del punto de agarre.

### Pelvis, columna y cabeza
La pelvis dirige el peso; el torso mantiene inclinación pequeña hacia delante. En carga desciende, en apoyo/impulso se eleva. La cabeza acompaña sin saltos; hombros y pelvis pueden contrarrotar sutilmente en tres cuartos. La plantilla usa pelvis X=0, torso inclinado 4 unidades en 37 de altura y una oscilación de 7 unidades pico a pico. Adaptar a escala y peso del personaje; en sprites pequeños suele bastar 1–3 píxeles de rebote perceptible. Evitar la flexión exagerada que haría parecer que el personaje está corriendo.

### Silueta, oclusión y accesorios
Dibujar primero miembro lejano, luego torso y finalmente miembro cercano, ajustando oclusión puntual según volumen y arma. Diferenciar el miembro lejano mediante sombra o menor contraste, no mediante longitud diferente. Capa, bufanda, cabello o cola siguen el movimiento con retardo sutil de 1–2 cuadros como punto de partida, con continuidad 16→01. El cuerpo no cambia de ancho por imagen, el rostro no cambia de identidad; las piezas rígidas del vestuario conservan proporciones. La luz, si es estática y direccional, puede requerir una variante izquierda.

## 5. Las 16 poses obligatorias
D e I son lados anatómicos. «Adelante» significa +X en este atlas. Las transiciones intermedias son parte del movimiento, no duplicados.

| F | Fila/col | Pierna D | Pierna I | Brazos y postura |
|---|---|---|---|---|
| 01 | 1/1 | Talón delante, rodilla casi extendida | Punta detrás | I adelante, D atrás; altura de contacto |
| 02 | 1/2 | Suela baja, flexiona para recibir peso | Punta comienza a liberar peso | Braceo continúa; pelvis baja |
| 03 | 1/3 | Apoyo plantar | Despega y flexiona rodilla | Codos acercándose al torso; pelvis baja |
| 04 | 1/4 | Apoyo plantar, cuerpo avanza | Rodilla flexionada, pie pasa hacia el centro | Brazos se aproximan al cruce |
| 05 | 2/1 | Apoyo bajo el cuerpo / cruce | Pie cruza y rodilla avanza | Brazos cruzan cerca de vertical; pelvis sube |
| 06 | 2/2 | Talón elevado, punta fija | Pie avanza, comienza extensión | D avanza, I retrocede; pelvis alta |
| 07 | 2/3 | Impulso sobre punta detrás | Extensión hacia delante | D adelante, I atrás; altura máxima aprox. |
| 08 | 2/4 | Punta detrás, aún apoyada | Talón preparado para aterrizar | D adelante, I atrás; pelvis empieza a bajar |
| 09 | 3/1 | Punta detrás | Talón delante, rodilla casi extendida | D adelante, I atrás; contacto inverso |
| 10 | 3/2 | Punta comienza a liberar peso | Suela baja, flexiona para recibir peso | Braceo continúa; pelvis baja |
| 11 | 3/3 | Despega y flexiona rodilla | Apoyo plantar | Codos acercándose al torso |
| 12 | 3/4 | Avanza con rodilla flexionada | Apoyo plantar | Brazos se aproximan al cruce |
| 13 | 4/1 | Pie cruza y rodilla avanza | Apoyo bajo el cuerpo / cruce | Brazos cerca de vertical; pelvis sube |
| 14 | 4/2 | Comienza extensión hacia delante | Talón elevado, punta fija | I avanza, D retrocede; pelvis alta |
| 15 | 4/3 | Extensión hacia delante | Impulso sobre punta detrás | I adelante, D atrás; altura máxima aprox. |
| 16 | 4/4 | Talón preparado para aterrizar | Punta detrás, aún apoyada | I adelante, D atrás; pelvis empieza a bajar |

**Poses clave:** F01 contacto D, F02–03 carga, F05 cruce, F06–07 elevación/impulso, F09 contacto I, F10–11 carga, F13 cruce, F14–15 elevación/impulso. F16→F01 completa el siguiente contacto D. No añadir F17=F01 al atlas: provocaría una pausa al repetir el primer cuadro.

## 6. Formato del atlas y anclaje
- 4 columnas × 4 filas de celdas cuadradas iguales. Orden row-major: F01, F02, F03, F04; F05…F08; F09…F12; F13…F16.
- Plantilla de calco: 1024×1024 px, celda 256×256, pivote local (128,238), arte de esqueleto exclusivamente (no es un sprite final).
- PNG RGBA sin fondo. Exportar arte final a 64×64, 96×96, 128×128 o 256×256 por celda según dispositivo, detalle y presupuesto; no confundir resolución de atlas con resolución de pantalla.
- Para una celda final C×C: pivote X=C/2, Y≈0,93C, ajustable una sola vez antes de dibujar. Margen de seguridad alrededor de manos/armas/capa y puntas de pies. Aumentar celda para armas grandes si es necesario.
- No recortar o centrar automáticamente cada frame por su bounding box. El pivote se mantiene en la misma coordenada local, incluso cuando se eleva la pelvis.
- Pixel art: dibujar a resolución nativa, exportar sin suavizado ni reescalado bilineal; nearest-neighbor al ampliar. Mantener paleta, tamaño de pixel, silueta e iluminación.
- Dividir cuerpo base y accesorios en capas/atlas sincronizados, siempre con mismo número de cuadro, tamaño y pivote.

## 7. Distribución temporal y velocidad
Punto de partida: 70 ms por frame (≈14,3 FPS), ciclo completo de 1,12 s, aproximadamente 107 pasos/min. 60–85 ms es un rango inicial de ajuste artístico; velocidad y duración deben sincronizarse. El motor no debe esperar 70 ms bloqueando el render: acumula tiempo.

La geometría original del JSON fue creada con segmentos de muslo y tibia de 35 unidades constantes, y avance de 6,5 unidades por frame. En coordenadas del mundo el punto de apoyo del talón/planta permanece inmóvil durante sus cuadros, y el de la punta durante el impulso. El desplazamiento de un ciclo es de 104 unidades normalizadas; escalarlo con el personaje (s píxeles por unidad). Velocidad objetivo = 104*s / 1,12 px/s. Ejemplo: si s=0,5, ciclo=52 px y velocidad≈46,4 px/s. No es obligatorio utilizar esa velocidad: ajustar duración según la velocidad real o rediseñar zancada para que encajen. No deslizar los pies para ocultar una velocidad incompatible.

Si se controla velocidad de manera continua, duración de ciclo = distancia de zancada / velocidad absoluta, sin dividir por cero (idle al detenerse). Si el motor usa dt variable, avanzar la fase según distancia recorrida; no según número de renders. En cinta o cámara que sigue al personaje, el fondo se desplaza pero la física del apoyo sigue en mundo.

## 8. Pseudocódigo del reproductor
```js
// Fase expresada en cuadros fraccionarios; render independiente del reloj.
const FRAME_COUNT = 16, COLS = 4;
const stridePx = 104 * characterScale;

// dt en segundos, vx en píxeles/segundo. Se mide desplazamiento real.
if (Math.abs(actualDx) > 0.001) {
  facing = actualDx > 0 ? 1 : -1;
  walkPhase = (walkPhase + Math.abs(actualDx) / stridePx * FRAME_COUNT) % FRAME_COUNT;
  const frameIndex = Math.floor(walkPhase);
  const col = frameIndex % COLS;
  const row = Math.floor(frameIndex / COLS);
  // Pivote local fijo. flipX solo modifica la apariencia, no la secuencia.
  renderAtlasCell(col, row, pivot, facing === -1);
} else {
  // Mantener orientación. Idle independiente; transición si está disponible.
  renderIdle(pivot, facing);
}
```
Al cambiar dirección sin detenerse, conservar fase como mínimo para no reiniciar siempre F01; si se necesita máxima calidad, implementar transición de giro que recupere el pie de soporte (un espejo instantáneo puede generar salto visual de pies). No reproducir 16→01 al caminar a izquierda: eso invierte causalidad temporal y aparenta caminar hacia atrás.
 
## 9. Aplicación a un nuevo personaje
1. Fijar diseño/Visual Lock: altura, anchura, cabeza, vestuario, proporciones, arma y mano ocupada.
2. Importar PNG transparente como capa guía 4×4 o usar JSON para posicionar articulaciones.
3. Generar silueta base con pelvis, hombros, puntos terminales y línea de suelo. Adaptar proporciones de todas las poses en conjunto, conservando segmento de longitud fija.
4. Crear primero F01, F05, F09 y F13; incorporar carga e impulso; cerrar hasta 16 cuadros con intermedios según tabla.
5. Colocar volumen sobre esqueleto: miembro lejano, tronco, miembro cercano, prendas, objeto fijo al agarre. Si hay un farol, añadir una oscilación secundaria discreta y verificable.
6. Revisar imagen por imagen antes de añadir acabado pixel art. Mantener proporciones y posición de accesorios.
7. Exportar y reproducir en bucle a escala real. Validar caminata en ambos sentidos con desplazamiento del suelo, no únicamente un GIF estacionario.
8. Integrar atlas y metadatos en runtime del juego; probar cambios de dirección, movimiento a baja y alta velocidad, detención, colisiones y paso sobre escenario.

## 10. Criterios de aceptación (QA)
- [ ] Dieciséis celdas válidas, todas de perfil, todas en orden temporal, sin frames vacíos ni repetidos por error.
- [ ] F01/F09 intercambian las extremidades; no solo se cambia color o se repite la misma pierna.
- [ ] F16→F01 continuo a velocidad normal y lenta; revisar 3 ciclos consecutivos.
- [ ] Contacto: talón, planta, desplazamiento del cuerpo, punta y despegue reconocibles.
- [ ] Un pie apoyado en cada frame; pie oscilante no atraviesa suelo.
- [ ] Rodillas y codos articulados coherentemente; longitudes de segmentos constantes a tolerancia de redondeo de 1 píxel.
- [ ] Cabeza y silueta reconocibles; oscilación controlada; no cambia la pose de cámara.
- [ ] Braceo contralateral, salvo mano ocupada de forma intencional.
- [ ] Artículos rígidos sin cambios de tamaño; agarre y capas correctos; ropa sin parpadeo.
- [ ] Celda, pivote y suelo constantes, alfa limpio, sin piezas cortadas.
- [ ] En movimiento real, el punto de apoyo se desplaza ≤1 píxel en coordenadas de mundo durante apoyo, considerando redondeo y escalado; excepcionalmente tolerar estilización acordada.
- [ ] Izquierda y derecha usan el mismo orden de fase; se prueba en runtime, no solo en una imagen.
- [ ] Inicio, fin y giro de marcha se ven coherentes; idle no reinicia fase cada tick.
- [ ] Aprobación visual a resolución final en pantalla objetivo.

## 11. Si el juego requiere dos direcciones físicas en un solo 4×4
La alternativa compacta utiliza 8 poses por dirección (dos pasos, cuatro muestras por paso). Filas 1–2 = derecha, filas 3–4 = izquierda. Extraer F01, F03, F05, F07, F09, F11, F13, F15 del master, en ese orden; reflejar o recrear según asimetría. Reproducir 140 ms por cuadro para conservar ciclo de 1,12s. Es más liviano, pero pierde intermedios y suavidad. Nunca reproducir los 16 de esa variante de manera consecutiva porque se alternarían giros de cámara.
 
Para personajes simétricos o arte sin lateralidad importante, el espejo horizontal conserva el aspecto y ahorra memoria. Para espada siempre en mano derecha, parche de ojo, tatuaje, uniforme asimétrico o iluminación fija, el espejo cambia el lado aparente: crear atlas izquierdo independiente (mismos 16 tiempos, orientación opuesta, con derecha anatómica ahora lejana) o usar una composición separada de accesorios y sombras. No inventar la mano dominante por la posición del sprite. El espejo del GIF es únicamente una demostración de orientación y fase.

## 12. Archivos que acompañan la especificación
- [Plantilla visual](assets/Pixel_Night_Plantilla_Marcha_4x4.png): lámina numerada, pie apoyado y anatomía coloreada (D azul, I naranja). Es material de referencia.
- [Esqueleto transparente](assets/Pixel_Night_Esqueleto_4x4_Transparente.png): atlas de calco 1024×1024, sin fondo ni texto.
- [Previsualización GIF](assets/Pixel_Night_Preview_Marcha_4x4.gif): reproducción de las dos direcciones lado a lado, en el lugar, 70 ms por frame y loop infinito.
- [Datos de articulaciones](assets/Pixel_Night_Marcha_4x4_Joints.json): coordenadas reproducibles, longitudes, puntos de contacto, inclinación de pie y orden de cuadros, con origen en el suelo. Aplicar escala uniforme y convertir a coordenadas de celda: x=pivotX+s*jointX; y=pivotY+s*jointY.
- generar_guia.py: generador original opcional, documentado, requiere Pillow. Incluye comprobaciones automáticas de longitudes, alternancia y apoyo.

**Alcance verificado:** el modelo geométrico tiene 16 poses, segmentos de longitud constante, suelo no atravesado, un pie apoyado siempre, alternancia de las cadenas y puntos de apoyo constantes en coordenadas del mundo bajo el avance nominal. El GIF muestra ambos sentidos. No es una simulación biomecánica de fuerzas, captura de movimiento ni prueba integrada del motor de Pixel Night. Se debe revisar la naturalidad de la caminata con el diseño definitivo del personaje y comprobarla dentro del juego.

## 13. Referencias y fundamentos
- Monmouth University, *Movement: Walk Cycle*: https://animation.monmouth.edu/instruct/animation/walk-cycle/ — poses de contacto, carga, cruce, impulso y eliminación de la duplicación del último cuadro.
- AnimSchool, *Walk Cycle Animation Tips*: https://blog.animschool.edu/2024/03/14/walk-cycle-animation-tips/ — poses principales, balance y distribución de peso.
- American Academy of Physical Medicine and Rehabilitation, *Biomechanics of Normal Gait*: https://now.aapmr.org/biomechanics-normal-gait/ — apoyo, oscilación, doble apoyo, contacto de talón, elevación de talón y despegue de punta. Referencia anatómica general, no parámetros medidos del personaje.
