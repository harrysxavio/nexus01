# Estándar de rig y consistencia anatómica — v0.19
Decisión del propietario: adoptar rig para evitar pedir consistencia repetidamente; aplicar a todos los personajes. Tovan v0.14 sigue siendo referencia aprobada. Separar arte de autoría del recurso runtime.

## Arquitectura gráfica
Modelo maestro por arquetipo con vistas necesarias, medidas y piezas reutilizables. Esqueleto por raza cuando compatible, no forzar idéntico cuerpo a todos los arquetipos. Piezas RGBA con pivote local, parent, orden de capas, vistas, variantes de mano/rostro, límites y máscaras. Mantener escala constante; las poses cambian articulaciones, no la identidad. Los objetos externos tienen sus propios anclajes y existen independientemente de la postura. El rig se utiliza fuera del ESP32, donde se reproducen spritesheets preexportados; no se ha aprobado ejecutar rig en placa.

## Etapas y puertas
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

El apartado de arquitectura, etapas y estado v0.19 describe el piloto técnico y se conserva como historial; cuando sugiera usar recortes para un movimiento primario, prevalece la regla v0.20.
