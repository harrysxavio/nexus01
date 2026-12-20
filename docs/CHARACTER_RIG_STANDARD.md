# Estándar de consistencia anatómica y rig opcional — v0.20
La decisión histórica v0.19 de aplicar rig a todos los personajes queda sustituida por la arquitectura Sprite-First vigente del MVP. Tovan v0.14 sigue siendo referencia de identidad y anatomía para sus derivados. Las poses completas aprobadas por fuente son la representación primaria de movimientos que cambian silueta, apoyo, perspectiva u oclusión. El rig es opcional, no una puerta universal, y se reserva para movimiento secundario corto y compatible. Separar arte de autoría del recurso runtime.

## Arquitectura gráfica (v0.19, historial de implementación)
Modelo maestro por arquetipo con vistas necesarias, medidas y piezas reutilizables. Esqueleto por raza cuando compatible, no forzar idéntico cuerpo a todos los arquetipos. Piezas RGBA con pivote local, parent, orden de capas, vistas, variantes de mano/rostro, límites y máscaras. Mantener escala constante; las poses cambian articulaciones, no la identidad. Los objetos externos tienen sus propios anclajes y existen independientemente de la postura. El rig se utiliza fuera del ESP32, donde se reproducen spritesheets preexportados; no se ha aprobado ejecutar rig en placa.

Las piezas, el esqueleto y las etapas G-R1–G-R5 describen el laboratorio histórico de rig. Solo se aplican cuando RB08 selecciona un rig compatible; no son requisitos para crear poses completas, expresiones o secuencias Sprite-First.

## Etapas y puertas del rig opcional
G-R1: referencia, anatomía y medidas; neutral idéntico en cutout.
G-R2: piezas ocultas, articulaciones con solape, mano abierta/cerrada/agarre, parpadeo, capa y pelo, piernas flexionadas; probar cada articulación en rango útil. Vistas adicionales cuando la acción lo requiera; revisión artística obligatoria.
G-R3: pose neutral, sentarse, descanso sentado, levantarse, manos a boca, comer y beber con props separados. Validar puntos de contacto en toda la transición (suelo, asiento, taza, alimento). No subir una secuencia fallida a sprites/.
G-R4: reexportar movimientos existentes que lo necesiten; correr, atacar, defender, magia, impacto, recuperación y celebrar. No borrar clips aceptados antes de sustitución aprobada.
G-R5: compartir movimiento en otros Ursak, luego Aethrakar y Lethari; NPC/enemigos según función. Probar 410×502 y hardware.

## Validación
Fijar medidas comparables y tolerancias antes de generar (por defecto objetivo ±1 px en medidas comparables a escala técnica, con perspectiva documentada). Validar hashes, dimensiones, alfa, articulaciones y límites, recorte, pose neutral, continuidad, apoyo y props. Renderizar comparación al mismo tamaño; revisión humana del cuerpo entero y rostro, costuras, ropa, color y movimiento. No marcar aprobado si solo pasó matemática. La longitud matemática no demuestra calidad de articulación raster. Reducir alcance si falta superficie oculta. No mantener rechazos activos; no reescribir historial sin instrucción explícita.

## Estado v0.19
Piloto técnico real: 15 capas extraídas del sprite v0.14, 14 conexiones, pivotes manuales, reconstrucción neutral exacta en píxeles visibles; 100 conjuntos de rotaciones, 1400 comprobaciones matemáticas de longitud; prueba de un brazo. No se ha validado movimiento completo, posturas sentadas, contacto con comida/taza, otras vistas ni hardware. No se considera un rig final. Ver rig/v019 de Tovan.

## Método actualizado — poses completas para movimiento primario (v0.20)

Esta regla actualiza el método de producción; no cambia la aprobación de arte ni convierte pruebas en assets de producción. Se aplica a Raiders, NPC, enemigos y criaturas. La referencia aprobada de cada personaje sigue siendo la fuente de identidad, proporciones, paleta, vestuario y escala.

### Elegir la representación por el movimiento
- **Poses completas para movimiento primario:** cuando cambien de forma visible la silueta, el apoyo/peso, el escorzo, la perspectiva o el orden de oclusión (por ejemplo, caminar, sentarse, levantarse, correr o acciones amplias), construir cada pose como una imagen corporal completa guiada por el maestro. No trasladar ni rotar un recorte visible de una pose neutral para simular esos cambios. Esto evita huecos, bordes cortados, estiramiento y pixelado discontinuo.
- **Rig de recortes para movimiento secundario:** usarlo para acciones cortas y de rango reducido —como respiración sutil, parpadeo, cabello o capa— solo si las superficies ocultas, articulaciones solapadas y máscaras mantienen las uniones cubiertas y la identidad estable.
- **Enfoque híbrido permitido:** una pose corporal completa puede combinarse con capas reutilizables o rig para detalles secundarios. No se redibuja libremente el personaje: cada pose debe preservar y cotejarse con el maestro aprobado. Si el movimiento exige una vista nueva, documentarla y revisarla contra el modelo antes de producir el clip.

### Mecánica de movimiento
- **Respiración de pie:** mantener pies y pelvis estables; comunicar respiración mediante cambios pequeños y coordinados de caja torácica, hombros, cuello, ropa y, si aplica, cabello/capa. No subir y bajar el torso entero ni sustituir la respiración por una inclinación repetida.
- **Caminata bípeda:** alternar el pie adelantado entre apoyos, incluir transferencia de peso y poses de paso/paso intermedio; conservar un pie plantado durante su apoyo y evitar que ambas piernas parezcan arrastrarse juntas. Adaptar el ciclo a la anatomía y perspectiva del personaje.
- **Sentarse y levantarse:** tratarlos como transiciones con inicio y final definidos, no como loops invertidos automáticamente. Mantener contacto de pies con suelo y pelvis con asiento durante los intervalos correspondientes; verificar manos/props si intervienen.

### Revisión y aprobación
Probar a tamaño nativo (96×112 cuando corresponda) y en composición 410×502 con escala entera y sin suavizado. Revisar anatomía, cabeza/rostro, vestimenta, continuidad, contornos, píxeles, transparencia, recorte y contactos en toda la secuencia. Para loops, inspeccionar la unión entre último y primer cuadro y confirmar continuidad perceptual; que el GIF esté configurado para repetirse infinitamente no demuestra que el movimiento sea fluido. La validación geométrica y la inspección visual son puertas separadas. Entregar GIF real de revisión por clip; no declarar aprobación del usuario ni QA que no se haya observado. Solo después de aprobación visual se preparan spritesheets y metadatos de producción y se publican en rutas equivalentes de GitHub/Drive según corresponda. Esta actualización no autoriza subir pruebas rechazadas ni sustituir la base aprobada.

El apartado de arquitectura, etapas y estado v0.19 describe el piloto técnico y se conserva como historial; cuando sugiera usar recortes o un rig para un movimiento primario, prevalece Sprite-First v0.20.

## Puerta de movimiento antes de mostrar un GIF

1. **Definir poses clave antes de interpolar.** Para cada clip, registrar por cuadro clave qué extremidad actúa, dónde está el peso, qué contactos deben mantenerse y qué capa oculta cada extremidad. Guardar una comparación a escala fija con el maestro aprobado. Para cambios amplios, construir poses completas guiadas por el maestro; no usar el piloto de recortes neutros como sustituto.
2. **Carrera bípeda.** Revisar dos zancadas completas: apoyo, carga, impulso y recuperación de cada pierna. El pie de apoyo no patina respecto al suelo; el pie libre pasa hacia delante, no solo sube y baja. Puede haber una fase aérea breve si es coherente con la referencia: nunca convertirla en un salto alto. El brazo contrario acompaña a la pierna que avanza. Revisar inclinación, transferencia de peso y siluetas de ambas piernas sin depender de marcadores. Rechazar si parece una caminata acelerada o si un lado no se puede seguir.
3. **Verificar el GIF exportado, no solo el rig.** Ver el movimiento a velocidad real, luego cuadro a cuadro, incluidos el último y el primero. Confirmar identidad, manos y pies sin duplicados, articulaciones sin cortes y contactos visibles. Para transiciones, comprobar inicio, cambio de apoyo y final; para actividades, comprobar el contacto con asiento u objeto mientras corresponda. Probar a 96×112 y en composición 410×502 cuando aplique.
4. **Registrar la evidencia y bloquear si falta.** Anotar referencia, cuadros clave y resultado por control como conforme, fallido o no verificado; identificar los cuadros que fallan. La cantidad de capas, las coordenadas y la repetición infinita no prueban naturalidad. Un fallo o control pendiente impide enviar el GIF para aprobación. La aprobación del propietario sigue siendo un paso separado.

### Tovan: secuencia de referencia para autorizar la interpolación de carrera

Esta es una guía de pose, no arte aprobado. Usar el maestro v0.14, cámara y escala fijas. Identificar izquierda y derecha anatómicas, no el lado de la pantalla; no espejar el vestuario. Preparar ocho poses: las cuatro de la tabla y repetir con los lados anatómicos intercambiados. Las fases no imponen duraciones iguales.

| ID / fase | Apoyo y pierna izquierda | Pierna derecha | Brazos |
| --- | --- | --- | --- |
| P01 · Contacto izquierdo | Pie delante de pelvis toca suelo; rodilla flexible | Detrás, en el aire | Derecho delante |
| P02 · Carga izquierda | Pie fijo respecto al suelo; pelvis pasa por encima | Talón se recoge; rodilla empieza a avanzar | Ambos pasan hacia el centro |
| P03 · Impulso izquierdo | Extiende hacia atrás y despega de punta | Rodilla avanza | Izquierdo avanza |
| P04 · Vuelo bajo hacia derecha | Se recoge, sin apoyo | Extiende hacia el siguiente contacto sin bloquear rodilla | Izquierdo delante; sin reiniciar el balanceo |
| P05 · Contacto derecho | Detrás, en el aire | Pie delante de pelvis toca suelo; rodilla flexible | Izquierdo delante |
| P06 · Carga derecha | Talón se recoge; rodilla empieza a avanzar | Pie fijo respecto al suelo; pelvis pasa por encima | Ambos pasan hacia el centro |
| P07 · Impulso derecho | Rodilla avanza | Extiende hacia atrás y despega de punta | Derecho avanza |
| P08 · Vuelo bajo hacia izquierda | Extiende hacia P01 sin bloquear rodilla | Se recoge, sin apoyo | Derecho delante; sin reiniciar el balanceo |

P01–P08 son ocho poses explícitas; continuar con la construcción offline sin pedir una confirmación intermedia. Mantener las asimetrías del maestro en ambas mitades. Registrar las oclusiones reales por pose en la lámina, no inferirlas del nombre de la fase.

- **Pelvis y torso:** leve inclinación hacia delante, transferencia de peso entre apoyos y oscilación vertical corta; no subir y bajar el cuerpo como bloque.
- **Cabeza y cara:** conservar tamaño, rasgos y dirección de mirada; compensar el movimiento del torso sin desplazar el cuello de su unión.
- **Hombros, codos y manos:** contrabalancear la pelvis; el codo flexiona sin cambiar longitud del brazo. Una mano por muñeca; si se oculta, registrar qué capa la tapa.
- **Rodillas, tobillos y pies:** distinguir las dos trayectorias, marcar contacto y despegue y revisar que el pie libre avance. Verificar el pie plantado respecto al suelo en una prueba con avance, no respecto a la celda de un ciclo en el sitio.
- **Capa, pelo y ropa:** movimiento secundario con retardo corto; preservar los accesorios asimétricos y resolver oclusiones sin tapar toda la transferencia de peso.

Antes de interpolar, adjuntar una lámina de las ocho poses a escala fija que marque pelvis, hombros, codos, muñecas, rodillas, tobillos y apoyos. Si una fase no se reconoce o falta una superficie, corregir esa pose primero; no rellenarla con cuadros extra ni con recortes neutros. Después aplicar la puerta del GIF exportado. Este proceso se reutiliza; esta secuencia concreta no se impone a movimientos distintos ni a otras anatomías.


## Caminata bípeda lateral 4×4 — contrato de 16 cuadros

**Alcance:** esta secuencia se usa únicamente cuando se solicita una caminata bípeda lateral en una hoja 4×4. No es la guía de marcha cuadrúpeda, no es una carrera y no reemplaza clips existentes, manifiestos vigentes ni aprobaciones (incluidos los walks v014/v015 y cualquier revisión aprobada). El nombre **4×4** significa aquí **4 columnas × 4 filas que contienen 16 cuadros consecutivos**, no cuatro direcciones con cuatro cuadros cada una.

### Cámara, postura inicial y lectura

- Perfil constante mirando a la derecha durante los 16 cuadros. No alternar frente, espalda, tres cuartos ni dirección de cámara. La variante que mira a la izquierda se refleja como ciclo completo solo si la identidad y los accesorios asimétricos lo permiten.
- Numerar F01–F16 y leer por filas, de izquierda a derecha y de arriba abajo: F01–F04, F05–F08, F09–F12, F13–F16.
- Conservar en toda celda el mismo lienzo, escala, línea de suelo, pivote y ubicación de referencia del cuerpo. No autocentrar cada cuadro por su caja de píxeles.
- Las palabras «izquierda» y «derecha» indican lados anatómicos del personaje, no lados de la pantalla. La pierna que avanza se acompaña con el brazo contrario.
- Pose de partida F01: pie derecho adelante, pie izquierdo atrás; brazo izquierdo adelante y brazo derecho atrás. El pie derecho recibe el apoyo mientras la pierna izquierda comienza a liberarse.
- Es caminata normal: flexionar la rodilla lo suficiente para despejar el pie y avanzar; no levantar la rodilla exageradamente como marcha militar ni introducir una fase de salto.

### Secuencia temporal obligatoria

| Cuadros | Piernas y peso | Brazos, torso y resultado esperado |
|---|---|---|
| F01–F04 — la pierna izquierda se recoge y alcanza su punto alto | F01 conserva el pie derecho adelante y el izquierdo atrás. F02 carga el apoyo derecho. F03 libera el pie izquierdo y empieza a flexionar su rodilla. F04 muestra el punto alto moderado de la pierna izquierda, con el pie despejado y viajando hacia delante; la pierna derecha sostiene el peso. | El brazo derecho comienza atrás y avanza hacia el centro; el izquierdo retrocede desde delante. El torso baja levemente al cargar y se estabiliza. No mover ambas piernas como un bloque. |
| F05–F08 — la pierna izquierda baja y hace contacto | La pierna izquierda continúa hacia delante con la rodilla flexionada; luego extiende gradualmente y baja. F07 prepara el contacto sin atravesar el suelo. F08 hace contacto con el talón izquierdo adelante. La pierna derecha sigue siendo apoyo hasta que la izquierda reciba peso. | El brazo derecho cruza el centro y llega delante; el izquierdo llega atrás. Transferir el torso sobre el nuevo apoyo sin cambiar tamaño ni inclinación bruscamente. |
| F09–F12 — la pierna derecha se recoge y alcanza su punto alto | La izquierda acepta el peso. F09 inicia la descarga de la derecha; F10 despega su pie y empieza a flexionar; F11 avanza despejando el suelo; F12 muestra el punto alto moderado. La pierna izquierda sostiene el cuerpo. | El brazo izquierdo comienza atrás y avanza hacia el centro; el derecho retrocede desde delante. La pelvis responde al cambio de apoyo con un movimiento pequeño y continuo. |
| F13–F16 — la pierna derecha baja y prepara el contacto | La pierna derecha avanza y extiende gradualmente. F15 baja el pie; F16 lo deja a punto de contactar adelante, con la pierna izquierda atrás. El contacto derecho de F16→F01 debe leerse como continuación del ciclo. | El brazo izquierdo llega delante y el derecho atrás. F16 debe enlazar con F01 sin pausa perceptible, pero **no copiar exactamente sus píxeles**: repetir el mismo cuadro en el borde del loop crea una detención. |

Los cuadros indicados como punto alto o contacto son claves de lectura; F02–F03, F05–F07, etc. deben mostrar transiciones graduales, no saltos entre poses. Durante el apoyo, el pie correspondiente queda fijo en coordenadas de mundo mientras el cuerpo pasa sobre él. En una hoja «en el sitio», esto se traduce en una trayectoria coherente del cuerpo y del pie relativa al pivote; el runtime debe sincronizar el avance del personaje con la zancada para que el pie no patine.

### Entrega y revisión obligatorias

1. Construir exactamente 16 celdas con la secuencia anterior. Para facilitar revisión, se permite entregar una copia temporal numerada; los números no deben quedar horneados en el sprite final.
2. Mantener Visual Lock: misma identidad, anatomía, ropa, paleta, proporciones, luz y vista. Mantener articulaciones y longitudes estables; manos y pies no aparecen, desaparecen ni cambian de forma sin oclusión explicable.
3. Revisar el atlas estático **cuadro por cuadro** y reproducir el GIF exportado a escala nativa y dentro de la composición 410×502 cuando aplique. Ver al menos tres ciclos, a velocidad nominal y lentamente. Revisar expresamente F16→F01.
4. Marcar cada control como PASS, FAIL o NOT_VERIFIED. Comprobar orden y número de cuadros, pivote/suelo, braceo contralateral, transferencia de peso, despeje del pie oscilante, estabilidad del pie apoyado, continuidad de silueta, ausencia de saltos/patadas y costura del bucle. Si solo se inspeccionó una imagen, la continuidad temporal es NOT_VERIFIED.
5. Corregir los cuadros concretos que fallen y volver a reproducir el GIF corregido. Una cuadrícula visualmente atractiva no demuestra una caminata válida.
6. Entregar PNG transparente, GIF de revisión real y metadatos: tamaño de celda, filas/columnas, orden, pivote, duración por cuadro, loop y política de espejo. Elegir y probar la duración según el personaje y la velocidad de traslado; no inventar una cadencia universal ni mover al Raider a velocidad incompatible con el apoyo.

Esta ficha convierte la secuencia del propietario en una especificación reproducible; no constituye aprobación de un arte, animación, personaje o build.
