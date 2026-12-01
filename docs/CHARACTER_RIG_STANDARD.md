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
## Recepción de modelos maestros RB01
Consultar [CHARACTER_CREATION_STANDARD.md](CHARACTER_CREATION_STANDARD.md) y catálogo Ursak antes de G-R1. Confirmar vistas y asimetrías, landmarks y escala contra originales. No confundir aprobación visual con anatomía medida ni animación validada. Tovan v0.14 sigue siendo maestro técnico.
