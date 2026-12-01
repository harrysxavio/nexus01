# Estándar de autoría narrativa RB03 — v001
Estado: propuesta de formato editorial y de integración; no modifica el reglamento ni el firmware. Se aplica inicialmente a RB-A01–A05.

## 1. Una aventura es un grafo, no una rama de Git
Mantener la aventura y sus variantes en el mismo Markdown mientras sea legible. Git versiona cambios de los autores, no decisiones del jugador. Un archivo por aventura; si crece, carpeta RB-Axx con README.md y escenas numeradas. Las rutas usan IDs estables y enlaces relativos. No reutilizar IDs retirados. Mantener el piloto existente.

## 2. Separar contenido literario, reglas y secretos
Cada escena indica región/nodo, entrada, texto visible, diálogos, acciones sugeridas, condiciones de elegibilidad, resultado permitido, siguiente escena, consecuencias persistentes, variantes, cues de animación y notas reservadas. El texto narrativo nunca contiene puntuaciones ni explica el motor. Los secretos de autor no entran en el paquete visible ni en el contexto de IA antes del desbloqueo. El repositorio es público: cualquier texto publicado, incluidos spoilers ficticios, es accesible a lectores del repositorio; no almacenar datos personales ni secretos operativos.

## 3. Convención de identificadores
- Aventura: RB-A01, RB-A02...
- Escena: A01.S01, A01.S02, A01.S03A (rama); los encabezados abreviados 03A se interpretan dentro de su aventura.
- Texto variante: A01.S01.P (abreviado S01.P en el archivo local).
- Viaje: A03.T; retorno: A02.R01; prerrequisito narrativo: A05.PRE; cierre: A05.END.
- Hecho: snake_case, p.ej. beast_freed. IDs candidatos hasta validar el registro global.
- Las filas del grafo señalan transiciones; el contenido visible vive en secciones del mismo Markdown. Las acciones de observar se resuelven con autonomía del Raider y elegibilidad según reglas vigentes, no con elección arbitraria del narrador.

## 4. Contrato lógico candidato
Ejemplo de bloque editorial para migración futura a datos. No es código ejecutable ni sustituye RULES_V011 / DUAL_AGENCY_V012.

```yaml
# Metadatos de ejemplo; no mostrar al jugador.
adventure_id: RB-A02
scene_id: A02.S02
map_node: bosque
options:
  - id: A02.S02.A
    intention: "Reducir el ruido y despejar el camino"
    requires: ["action_valid"]
    next_scene: A02.S03A
    outcome: beast_waiting
  - id: A02.S02.B
    intention: "Liberar a la criatura"
    requires: ["safe_position", "compatible_tool"]
    next_scene: A02.S03B
    outcome: beast_freed
  - id: A02.S02.C
    intention: "Retirarse y advertir a otros"
    requires: ["safe_retreat"]
    next_scene: A02.S03C
    outcome: beast_hazard_marked
# action_valid y demás son predicados ilustrativos; validar con motor real.
```

## 5. Persistencia y convergencia
Guardar, por instancia de aventura, la escena actual, opción sugerida, acción final del Raider, resultado, descubrimientos, cambios de relación, objetos y costes autorizados, y memoria narrativa. Cada resolución tiene ID de evento único para que un reintento de red no duplique efectos. Los estados mutuamente excluyentes describen el desenlace inicial; un hecho posterior (beast_freed_after_return) actualiza el estado actual sin borrar la historia. Mantener hechos históricos separados de estado material actual. Las pausas no son finales y no disparan tragedias fuera de pantalla. El motor valida antes de guardar y de animar. Las aventuras futuras consultan hechos y estado del mapa, no el nombre del archivo ni un resumen generado.

## 6. Flujo de producción
Autoría en Markdown -> revisión literaria y de canon -> extracción a datos versionados (formato JSON candidato, no mantener dos fuentes editables a mano) -> validación estática de referencias y condiciones -> pruebas de partidas y hardware -> empaquetado local para microSD. No exigir que ESP32 procese Markdown/YAML en tiempo real: una herramienta de compilación posterior puede generar estructuras compactas e índices. El modo clásico lleva textos escritos; IA opcional solo personaliza texto ya autorizado y tiene fallback.

## 7. Lista de aceptación antes de implementar
- Todos los destinos existen o están declarados como salida/pausa/refugio; no hay caminos involuntariamente muertos.
- Toda opción ejecutable tiene requisitos, riesgo visible cuando corresponda, texto de salida y resultado autorizado.
- Toda rama mayor tiene texto literario y efectos definidos. Las variantes condicionales no inventan NPC, ítems, rutas o recuerdos ausentes.
- Prueba de rutas sin IA, sin don, sin segundo jugador y sin red; opciones incompatibles se ocultan o explican. Verificar consentimiento.
- Probar cada desenlace y retorno, reanudación y duplicado de evento; las rutas geográficas consultan el grafo y los resultados previos.
- Revisar los nueve arquetipos, concordancia y voces; probar paginación de 20–35 palabras como referencia, botones y lectura real 410×502.
- Los cues de animación apuntan a capacidades disponibles o se marcan pendientes. Nunca inventar un efecto de magia.
- Separar secretos de autor de contenidos distribuidos. No copiar el repositorio completo a microSD.
- Aprobación humana de texto/canon y validación técnica por separado.

## 8. Recomendación para volumen futuro
Añadir aventuras pequeñas opcionales y escenas de retorno a personajes existentes entre arcos mayores. Evitar explosión combinatoria: ramificar en momentos con significado, converger manteniendo memoria y reutilizar escenarios; escribir variaciones breves por contexto y desenlaces completos cuando cambie el mundo. Antes de añadir una nueva aventura, revisar sus hechos de entrada/salida y efectos sobre mapa, relaciones, magia, arte y otras aventuras.
