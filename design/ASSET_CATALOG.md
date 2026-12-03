# Inventario maestro de producción visual
## Alcance confirmado
Todo recurso se guarda en GitHub por disciplina; discusión por chat referenciando rutas/commits. Publicar los assets originales, los exportados, preview y metadatos cuando existan. No limitar producción a Tovan. No generar todas las combinaciones de todas las animaciones si no aportan al juego.
## Lotes
| Lote | Contenido | Estado |
|---|---|---|
| 01 | Tovan ancla, idle, walk, retrato, Santuario | Ancla publicada; resto piloto local |
| 02 | Tovan: sentarse/descansar, comer, leer, meditar, escribir/escuchar, interactuar, reaccionar | Pendiente |
| 03 | Tovan: ataque con arma, defensa/esquiva, magia, impacto, recuperación, victoria | Pendiente |
| 04 | Oso polar y rojo: hoja maestra, retratos, variantes y clips reutilizados | Pendiente |
| 05 | Tres castas Aethrakar y tres Lethari: bases, variantes, retratos y clips | Pendiente |
| 06 | Ressa, niña Ruvani, Basto; guardián del puente, Centinela de las Cenizas | Pendiente |
| 07 | Hordas, criaturas, otros NPC, encuentros de laberinto y escape | Pendiente |
| 08 | Fondos y capas ambientales del piloto, mapa y recursos de exploración | Pendiente |
| 09 | Armas, objetos, iconos de habilidades, efectos arcanos y audio | Pendiente |
| 10 | UI/UX completa, previews, QA de pantalla física y rendimiento | Pendiente |
## Matriz de recursos
| Grupo | Estáticos | Animados |
|---|---|---|
| Raiders (9 arquetipos) | hoja maestra, base, retrato neutral/emociones, paletas | idle, walk, sentarse/descansar, comer, leer, meditar, escuchar/escribir, interactuar, reacción, ataque, defensa, magia, impacto, recuperación, celebración |
| NPC recurrentes | retrato, poses y variantes | idle/hablar, caminar, interacción/reacción; combate solo si participa |
| NPC ocasionales | retrato o pose | loop opcional |
| Jefes | concepto, poses, fase y silueta | idle, amenaza anticipada, ataque, impacto, transición, resolución |
| Hordas y criaturas | siluetas, grupo, retrato si relevante | loop, avance, ataque/retirada según función |
| Ambientes | fondo, primer/medio plano, objetos interactivos | fuego, agua, lluvia, bruma, luz, puertas y eventos selectivos |
| Mapas | atlas, regiones, rutas, laberintos | transiciones/posición, no mapa completo animado |
| Equipo y magia | icono y overlay de arma/objeto | barrera, curación, invocación, revelación y otros cues reutilizables |
| UI | componentes y pantallas | transiciones y feedback no bloqueantes |
## Contrato y control
Por recurso: ID estable, ruta, versión, estado visual, estado de transferencia, resolución, alfa, pivote, clips/fps, fuente/licencia, dependencia, SHA256, estado QA. 80×96 piloto, 128×128 retrato piloto, escala 2×, 410×502 pantalla. Tres bases anatómicas, nueve variantes; reutilización de poses y efectos no garantiza ahorro de almacenamiento. Priorizar miniSD 32 GB como biblioteca, no RAM. Ver [biblia](../docs/ART_BIBLE_V013.md). QA: coherencia, silueta, movimiento, continuidad, botones, rendimiento, consumo, fuente. No publicar arte no producido como si existiera. Revisión con ruta + commit + feedback. El importador de v0.13 conserva bytes exactos y no realiza commit/push automáticamente.

## QA y transferencia v0.13
Lote 01: validaciones locales de tamaño, alfa, cuadros, duración y alineación vertical completadas; QA de movimiento y placa pendientes. Ver [QA](characters/ursak/bambu/tovan/QA_V013.md), [protocolo](DELIVERY_PROTOCOL.md). No cambiar estado de 16 binarios pendientes hasta verificar subida. Priorizar sentarse/descansar, leer/meditar y retratos en lote 02, luego restantes.

## Actualización 2026-11-30 — almacenamiento gráfico en Drive
El propietario confirma Google Drive (carpeta RuneBoy compartida en chat) como almacén de transferencia de binarios. Se subieron los 17 archivos originales v0.13 individualmente bajo sus rutas exactas design/... y el ZIP organizado en la raíz. Listado de Drive verifica 17/17 nombres, ubicaciones y tamaños, sin duplicados de este lote; SHA-256 remoto no comprobado. Se crearon las 12 carpetas por disciplina. El manifiesto conserva estado GitHub separado: transferencia a Drive no equivale a commit de binarios. Los identificadores de carpeta privada no se publican en el repositorio público. En cada lote futuro, guardar fuentes, exportaciones y previews en Drive con rutas idénticas, actualizar manifiestos/documentación GitHub y verificar subida. No cambiar estado artístico ni de hardware por esta transferencia.

## Revisión v0.14 — corrección de Tovan
Cuatro PNG fuente publicados en Drive, rutas en [manifiesto](asset-manifest-v014.json). Nuevo objetivo 96×112, idle 8, walk 12. Exportación técnica y GIF pendientes. v0.13 conservado.

## Exportación v0.14
Lote 01 de corrección: 10 nuevos archivos en Drive verificados por nombre/tamaño, incluyendo PNG 96×112, hojas de 8/12, GIF y comparativa Santuario. QA visual y hardware pendientes. Siguiente: aprobar la nueva base y suavidad antes de actividades cotidianas.

## Producción vigente
Tovan v0.14 aceptado como referencia. Lote 02: descanso, lectura y meditación pendientes de aprobación; no contabilizar pruebas rechazadas. Aplicar control de proporciones y coherencia en todas las poses.

## Lote 02 — v0.16
Tres actividades corregidas exportadas (descanso, lectura, meditación), 17 archivos Drive verificados por nombre/tamaño. [Manifiesto](asset-manifest-v016.json). QA visual de exportaciones pendiente. Siguiente lote dormir, escuchar/escribir, comer/beber; usar escala fija y reutilizar capas maestras cuando sea viable.

## Lote v0.17
Dormir, escuchar y escribir: fuentes corregidas aceptadas, 15 archivos exportados a Drive y verificados por nombre/tamaño. [Manifiesto](asset-manifest-v017.json). Revisión de exportación piloto y hardware pendientes. Siguiente: comer y beber, transición de posturas, combate.

## Rig técnico v0.19
Piloto de Tovan: 15 piezas, jerarquía, herramientas offline, prueba de brazo. [Registro](characters/ursak/bambu/tovan/rig/v019/README.md) · [Manifiesto](asset-manifest-v019-rig.json). No aumenta el conteo de actividades terminadas. Completar piezas ocultas y poses sentadas, comer/beber antes de producción de combate. Los recursos rechazados no se incorporan.

## Hojas maestras Ursak — RB01
Tovan y Rhydan (5 vistas) y Orven (4) aprobados visualmente y almacenados en Drive; comparación ilustrativa también almacenada. [Registro](characters/ursak/README.md) · [Manifiesto](asset-manifest-ursak-turnarounds.json). Pendientes cobertura opuesta, vista 135° de Orven, medición y rig. No contar como clips terminados. Estándar obligatorio docs/CHARACTER_CREATION_STANDARD.md.

## Ursak — hojas oficiales vigentes
Tovan, Orven y Rhydan: ocho vistas aprobadas y verificadas en Drive por nombre, tamaño y ubicación. Sustituyen hojas incompletas. [Inventario activo](characters/ursak/ACTIVE_ASSETS.md) y [manifiesto](asset-manifest-ursak-turnarounds.json) prevalecen sobre entradas históricas. 16 archivos obsoletos retirados; conservar rig v0.19 y base v0.14, pilotos v0.16/v0.17 hasta sustitución aprobada. No reimportar ZIP v0.13. No se ha validado rig ni hardware.

## RB01 — Saeryn aprobada
Hoja oficial de ocho vistas con códice separado en Drive, verificada por nombre, ruta y tamaño. [Manifiesto](asset-manifest-aethrakar-turnarounds.json). QA anatómica y rig pendientes; no contar como clip. Siguiente Maelor, luego Kaedra, uno a uno.

## RB01 — Maelor aprobado
Hoja oficial de ocho orientaciones, bastón separado, cuernos diferenciados y bolsillo lateral único previsto en muslo izquierdo. Drive verificado por nombre, ubicación y tamaño. [Manifiesto](asset-manifest-aethrakar-turnarounds.json). QA de asimetría y rig pendientes. Siguiente: Kaedra.

## RB01 — Kaedra aprobada / cierre artístico Aethrakar
Hoja oficial de ocho orientaciones, espada separada, cuatro cuernos en dos pares, rostro rudo y torso robusto. Drive verificado por nombre, ubicación y tamaño. [Manifiesto](asset-manifest-aethrakar-turnarounds.json). Las tres castas Aethrakar tienen hoja aprobada; QA anatómica y rig pendientes. Siguiente raza: Lethari, empezando por Elira.

## RB01 — Elira y Siven
Hojas aprobadas, ocho vistas y un objeto separado cada una, verificadas en Drive. [Manifiesto](asset-manifest-lethari-turnarounds.json). Ocho de nueve Raiders aprobados; QA anatómica y rig pendientes.

## RB01 — Neris y cierre de los nueve Raiders
Neris aprobada: ocho orientaciones, orejas redondeadas, hombreras de inspiración tecnológica ancestral y lanza separada. Drive verificado por nombre, carpeta y tamaño. [Manifiesto](asset-manifest-lethari-turnarounds.json). Nueve de nueve hojas maestras aprobadas artísticamente. QA técnica, rigs, sprites y hardware se controlan por separado.
