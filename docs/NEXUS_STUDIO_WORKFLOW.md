# NEXUS Studio — coordinación y calidad v1 (propuesta)
Fecha: 2026-12-06. Alcance: preproducción y prototipos visuales no productivos. No cambia canon, aprobaciones, alcance de firmware ni reglas existentes. Las decisiones del propietario y AGENTS.md prevalecen. Objetivo: impedir que arte, guion y código evolucionen de forma incompatible.

## Responsabilidades
| Área | Rol principal | Lecturas y controles | Entrega a |
|---|---|---|---|
| RB01 | Dirección artística y personajes | Biblia, creación de personajes, inventario activo, ocho orientaciones y asimetrías | Rig Lab, RB05, RB07 |
| RB02 | Diseño de niveles y escenarios | Continuidad RB03, mapa por nodos, composición 410×502, escala y zona de acción; variantes diurna/nocturna o estado interior solo si justificadas | RB03, RB07, RB06 |
| RB03 | Dirección narrativa | Estándar RB03, continuidad, agencia dual, texto completo y ramas; vincular IDs de escenas, NPC, poderes, encuentros | RB02, RB04, RB05, RB07 |
| RB04 | VFX y poderes | Skill arcane-vfx existente, contraste, duración, legibilidad día/noche, manifiesto y GIF | RB07, RB06 |
| RB05 | Bestiario/NPC | Biblia, demandas narrativas, maestro visual, anatomía y acciones requeridas, no aplicar rig bípedo a criaturas distintas | Rig Lab, RB03, RB07 |
| RB06 | Dirección técnica e integración | Contratos de recursos, ESP-IDF/LVGL, uso de RAM/PSRAM/SD, revisión de compatibilidad; no implementar sin autorización | Laboratorio Waveshare |
| RB07 | Diseño de combate y cinematografía | Agencia dual y reglas, storyboard, reuso de escenas y VFX, transiciones, lectura y objetivos táctiles, fallback local | RB01–RB06, Rig Lab |
| Rig Lab | Artista técnico de animación | Skill character-rig, estándar v0.20, handoff, piloto antes de escalar, QA mecánico y visual | RB01, RB05, RB07, RB06 |
| Laboratorio Waveshare | QA de dispositivo | BSP oficial, métricas, logs y pruebas físicas únicamente dentro del alcance autorizado | RB06 |

## Ciclo de trabajo común
1. Leer AGENTS.md, índice y documentos de la disciplina; verificar referencias vigentes en GitHub y disponibilidad de binarios en Drive. No confiar solo en memoria del chat.
2. Definir entregable e ID, dependencias, criterio observable, versión y estado; consultar las otras disciplinas por su documentación, no asumir acceso directo a sus conversaciones.
3. Producir candidato pequeño y comprobar coherencia con fuentes aprobadas; no repetir trabajos existentes.
4. Ejecutar los controles aplicables: automatizados, inspección visual/literaria, simulación y, solo cuando esté autorizada, placa física. Registrar pruebas reales, fallos y pendientes.
5. Presentar al propietario el arte/GIF/texto correspondiente y la evidencia; pedir aprobación únicamente cuando sea necesaria; no pedir reiterar requisitos ya acordados.
6. Publicar documentación/manifiesto en GitHub, binarios aprobados en Drive según ruta equivalente, verificar ubicación, distinguir hash local de verificación remota. No borrar ni reemplazar una dependencia aprobada sin reemplazo reproducible.
7. Actualizar estado y siguiente lote. Un chat no marca trabajo de otro como aprobado sin evidencia.

## Contrato de traspaso
Campos: asset_id, tipo, owner, versión, referencia aprobada y SHA-256 si disponible, dependencias (IDs/versiones), escena/quest relacionada, ruta de fuente y exportación, dimensiones/pivote/escala/cámara, estados o tiempos si procede, destino PC/ESP32, resultado de QA por control y evidencia, estado de aprobación, estado de publicación, limitaciones y siguiente responsable. No imponer un nuevo esquema a manifiestos existentes; mapear estos campos a ellos.

Estados separados: propuesta / candidato / QA técnico / QA visual / aprobado por dueño / exportado / publicado verificado / probado en placa. No marcar como aprobada una prueba pendiente ni considerar que un GIF o una simulación prueba rendimiento físico.

## Herramientas externas: evaluación, no instalación automática
- aldegad/sprite-gen (https://github.com/aldegad/sprite-gen): prioridad 1, prueba aislada con una referencia aprobada. Revisar código, licencia, commit fijo, dependencias y proveedores antes de ejecutar; no subir arte ni usar API de pago sin permiso. No reemplaza la skill de rig. Comparar resultados con el estándar v0.20.
- Donchitos/Claude-Code-Game-Studios (https://github.com/Donchitos/Claude-Code-Game-Studios): adoptar roles, revisión, diseño y QA; no importar plantilla completa ni sobreescribir AGENTS.md.
- htdt/godogen (https://github.com/htdt/godogen) y Coding-Solo/godot-mcp (https://github.com/Coding-Solo/godot-mcp): opcionales para laboratorio PC aislado; no generar un nuevo juego sobre nexus01 ni portar Godot a ESP32. Si se autoriza instalación, fijar versión, permisos y revisar dependencias.
- CoplayDev/unity-mcp (https://github.com/CoplayDev/unity-mcp): aplazado por no existir requisito Unity.
- Firmware: documentación oficial de la placa (https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-2.06), ESP-IDF y LVGL; skills de terceros son auxiliares, nunca autoridad sobre pinout/BSP.

## Presupuesto de diseño provisional
Pantalla 410×502, Tovan base 96×112 RGBA a escala 2× y pivote existente. Otros recursos conservan su propio estándar. Medir FPS, tiempo de carga, memoria máxima y fluidez; metas iniciales de evaluación: 12–15 fps para clips complejos y 20–24 si viable, sin convertirlas en rendimiento garantizado. Para 96×112 RGBA un cuadro decodificado ocupa 43.008 bytes; 12 cuadros 516.096 bytes sin overhead. No cargar todos los atlas ni extrapolar FPS desde PC. Considerar formatos nativos del motor, transparencia, caché acotada y precarga desde SD; elegir solo después de medir. Prohibido implementar firmware/backend por este documento.

## Prioridad de validación
Piloto único: Tovan carrera y respiración, una vista y base v0.14; revisar poses, contacto y ciclo contra docs/CHARACTER_RIG_STANDARD.md. Luego una transición sentado/de pie con asiento separado. Solo expandir por raza o NPC tras revisión y aprobación. No descartar clips aprobados por un piloto fallido.
