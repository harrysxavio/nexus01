# Tovan · Ursak Bambú
Dirección aprobada A2/B2/C3/D2. Referencia exacta publicada:

![Ancla Tovan 80×96](reference/anchor.png)

Sprite indexado de referencia, no spritesheet completo. Idle (6 cuadros), walk (8 cuadros) y retrato 128×128 producidos localmente como piloto; archivos exactos pendientes de transferencia. Ver [manifest](../../../../asset-import-v013.json). QA de continuidad, puntos de apoyo y rendimiento pendiente. No arma visible en Santuario. Próximos clips: descanso, sentarse, comer, leer, escuchar/escribir, interacción, reacción, ataque, defensa, magia, herido, recuperación y celebración. Compartir poses por raza y adaptar arte por casta.

## Disponibilidad actual
Archivos del lote v0.13 publicados en Drive y verificados por nombre, ruta y tamaño. Sus rutas coinciden con este repositorio. Importación a GitHub de los binarios pendientes aún no realizada; ver design/asset-import-v013.json. El arte sigue siendo piloto.

## Revisión v0.14
Nuevos originales en Drive bajo `sources/base-original-v014.png`, `sources/idle-original-v014.png`, `sources/walk-original-v014.png`. Ver [manifiesto](../../../../asset-manifest-v014.json). Pendiente normalización 96×112 y GIF. No sustituye todavía los clips piloto v0.13.

## Exportaciones v0.14
Sprite 96×112, idle 8 cuadros, walk 12 cuadros y GIF en Drive bajo sprites/ y previews/; metadatos en [clip-manifest-v014.json](clip-manifest-v014.json) y [QA_V014.md](QA_V014.md). Mantener v0.13, pendiente revisión de suavidad.

## Base vigente
Tovan v0.14 aceptado para continuar. Usar `sprites/base-v014.png` de Drive como referencia anatómica, escala 96×112, pivote (48,108). Actividades cotidianas pendientes de aprobación. Ver [control de consistencia](../../../../../docs/ART_BIBLE_V013.md).

## Actividades v0.16
Descanso, lectura y meditación: 4 poses por clip, escala anatómica aproximada anclada a v0.14. 17 archivos en Drive. [QA](QA_V016.md) · [metadatos](clip-manifest-v016.json). Exportaciones pendientes de revisión final; no rig compartido ni validación física.

## Actividades v0.17
Fuentes corregidas aprobadas; dormir, escuchar y escribir exportados como clips piloto de cuatro poses. 15 archivos en Drive, [QA](QA_V017.md) y [metadatos](clip-manifest-v017.json). Mantener v0.14 como base anatómica. Dormir sostiene cuadro final; respiración dormido pendiente.

## Rig técnico v0.19
[Modelo articulado piloto](rig/v019/README.md) en Drive; base v0.14 intacta. Piezas y herramientas en ZIP, prueba de brazo y QA matemático. No son clips finales. Falta validar posturas sentadas y props.

## Hoja maestra de giro aceptada
En Drive `reference/tovan-turnaround.png`, cinco vistas observadas. Tres vistas opuestas pendientes; comparar antes de adaptar a rig. La hoja no reemplaza el sprite maestro v0.14 ni valida el rig existente. Consultar estándar RB01.
