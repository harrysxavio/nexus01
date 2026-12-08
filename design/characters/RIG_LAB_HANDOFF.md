# Rig Lab — Guía de entrada de personajes (RB01)
Fecha: 2026-12-01. Punto de entrada operativo para rigs y animaciones de Rune-Boy. No sustituye los estándares enlazados.

## 1. Orden obligatorio de lectura
1. [AGENTS.md](../../AGENTS.md).
2. [Estándar de creación](../../docs/CHARACTER_CREATION_STANDARD.md) y [biblia artística](../../docs/ART_BIBLE_V013.md): identidad, anatomía, escala, vistas y estilo.
3. [Estándar de rig](../../docs/CHARACTER_RIG_STANDARD.md) y [skill rune-boy-character-rig](../../.agents/skills/rune-boy-character-rig/SKILL.md): puertas G-R1 a G-R5 y QA.
4. [Índice de personajes](README.md), [catálogo de arquetipos](catalogs/archetypes-v06.json) y README del personaje elegido.
5. [Inventario activo Ursak](ursak/ACTIVE_ASSETS.md), [manifiesto oficial](../asset-manifest-ursak-turnarounds.json) y, para otras razas, sus índices vigentes cuando existan.
6. README, metadatos y QA del rig existente, si lo hay.

Las decisiones vigentes y el inventario activo prevalecen sobre manifiestos históricos. Si la hoja de giro discrepa del sprite técnico, registrar y resolver la diferencia antes de reemplazar la referencia.

## 2. Qué leer de las carpetas
GitHub contiene reglas, fichas, manifiestos y estado de aprobación. Los PNG/GIF/ZIP no publicados en GitHub están en Drive bajo las mismas rutas relativas desde RuneBoy/. Obtenerlos de Drive o del clon local sincronizado. No asumir que un binario existe en GitHub por figurar en un README.

Dentro de design/characters/<raza>/<casta>/<personaje>/:

| Recurso | Uso |
|---|---|
| README.md | Índice activo y estado; leer primero. |
| reference/ | Hoja oficial, identidad y vistas. |
| sources/ | Complementos para piezas y superficies ocultas; contrastar con maestro. |
| sprites/ | Base técnica vigente y hojas de cuadros. |
| portraits/ | Referencia facial, no anatomía corporal. |
| rig/ | Piezas, jerarquía, código, poses y pruebas reutilizables. |
| previews/ | GIF de revisión, no fuente preferida de recorte. |
| clip-manifest*.json | Celdas, pivotes, secuencias y tiempos. |
| QA_*.md | Mediciones, resultados y limitaciones. |

No todas las carpetas existen todavía. Mantener armas, libro, taza, asiento y efectos separados del cuerpo; consultar design/equipment/ cuando haya recursos oficiales.

## 3. Entradas actuales de Ursak
Rutas relativas a design/characters/. Las tres hojas oficiales tienen ocho orientaciones aceptadas visualmente. Ángulos exactos, medidas y asimetrías siguen pendientes de QA.

| Personaje | PNG oficial en Drive | Punto de partida |
|---|---|---|
| [Tovan](ursak/bambu/tovan/README.md) | ursak/bambu/tovan/reference/tovan-turnaround-360.png | Base técnica v0.14 y rig piloto v0.19. |
| [Orven](ursak/albos/orven/README.md) | ursak/albos/orven/reference/orven-turnaround-360.png | Crear base técnica y medir articulaciones; códice separado. |
| [Rhydan](ursak/bermejos/rhydan/README.md) | ursak/bermejos/rhydan/reference/rhydan-turnaround-360.png | Crear base técnica; comprobar movilidad y solapes de armadura; hacha separada. |

### Tovan: continuar, no reiniciar
- Base técnica: ursak/bambu/tovan/sprites/base-v014.png, 96×112 RGBA, pivote de suelo (48,108), escala de presentación 2×. La nueva hoja de giro complementa esta base, no la reemplaza automáticamente.
- [Rig v0.19](ursak/bambu/tovan/rig/v019/README.md): en su ruta Drive está RUNE-BOY_v019_rig_tecnico.zip (piezas PNG, rig.json, código Python, poses y QA). Verificar hash según README; extraer en raíz de copia de trabajo revisando conflictos, pues el ZIP ya incluye las rutas. Piloto de 15 piezas y 14 conexiones, reconstrucción neutra exacta y prueba de brazo. No es rig final de cuerpo completo.
- Clips piloto: [v0.14](ursak/bambu/tovan/clip-manifest-v014.json) (idle/walk), [v0.16](ursak/bambu/tovan/clip-manifest-v016.json) (rest/read/meditate), [v0.17](ursak/bambu/tovan/clip-manifest-v017.json) (sleep/listen/write). Leer QA correspondiente; conservar hasta sustitución aprobada.
- Priorizar superficies ocultas, solapes y agarres; luego sit_down, seated_idle, stand_up, eat y drink. Entregar GIF por movimiento.
- No usar anchor.png de 80×96 como base, ni reimportar paquete retirado v0.13 ni hojas sustituidas.

### Orven y Rhydan
Medir landmarks propios. Reutilizar jerarquía y movimientos Ursak solo si pivotes, longitudes, límites, contactos y oclusiones son compatibles. No forzar proporciones ni modificar identidad. Construir piezas ocultas, variantes de agarre y vestimenta articulada. Aethrakar y Lethari esperan cierre artístico; no usar diseños rechazados.

## 4. Proceso de producción y QA
1. Resolver referencia aprobada, disponibilidad, versión y hash local; detectar discrepancias y dependencias.
2. Evaluar vistas reales: rostro, cabeza, torso, extremidades, vestuario, materiales, proporciones, simetría y accesorios. Registrar landmarks y escala común. Corregir faltantes antes de animar.
3. Separar piezas RGBA, articulaciones, límites y capas. No redibujar libremente el personaje por cuadro. Los objetos tienen anclajes propios. Mantener escala anatómica; no ampliar posturas sentadas.
4. Definir contactos suelo/asiento/objeto, poses, transiciones y bucles. Comprobar anatomía, solapes, transparencia, recorte, continuidad, duración y cierre cuando aplique; distinguir medición y revisión visual.
5. Renderizar offline. Entregar GIF de cada movimiento y vista de 410×502 para revisión, con escala documentada. Para otros personajes justificar cambios de celda/pivote.
6. Si falla QA, corregir antes de presentar. Obtener aprobación visual del propietario antes de publicar como clip válido. No declarar hardware validado sin pruebas físicas.
7. Tras aprobación, publicar fuentes necesarias, spritesheet, GIF, metadatos y QA en Drive/GitHub según ruta; comprobar subida, actualizar inventario y README. Retirar versiones sustituidas solo si no tienen dependencias; no borrar rig reproducible en uso.

## 5. Entregable por movimiento
ID, personaje, referencia y hash, vista, ruta PNG, celda, pivote, escala, secuencia y duración por cuadro, loop/transición, contactos, dependencias, GIF, preview 410×502 y QA. Registrar por separado aprobación artística, anatomía, rig, clip, publicación y hardware. No confundir prueba matemática con naturalidad visual. Los sprites se exportan offline para ESP32. No iniciar firmware ni backend por esta guía.

Mantener una sola referencia documental vigente. No duplicar material rechazado ni publicar IDs privados de Drive. Cualquier cambio de identidad requiere nueva aprobación.

## Entrada Aethrakar — Saeryn
Consultar [catálogo](aethrakar/README.md), [ficha](aethrakar/argenteos/saeryn/README.md) y [manifiesto](../asset-manifest-aethrakar-turnarounds.json). Hoja de ocho orientaciones aprobada, no rig validado. Construir anatomía de raza con articulaciones propias de alas retraídas y cola; validar escala, contacto y oclusiones. No sustituir alas por capa de tela ni redibujar identidad. Maelor aprobado artísticamente: [ficha](aethrakar/jade/maelor/README.md). Verificar el bolsillo único de muslo izquierdo anatómico en todas las vistas antes de rigging; cuernos propios, cola y alas articuladas. Kaedra aprobada artísticamente: [ficha](aethrakar/obsidianos/kaedra/README.md). Cuatro cuernos en dos pares fijos, comprobar oclusión y continuidad en ocho vistas; torso robusto, armadura y alas articuladas. Las tres hojas Aethrakar están aprobadas, rig pendiente.

## Entrada Lethari
[Catálogo](lethari/README.md) y [manifiesto](../asset-manifest-lethari-turnarounds.json). Elira y Siven aprobados; rig pendiente. Adaptar anatomía de liebre, orejas y cola articuladas; verificar ropa flexible, asimetrías y escala. Conservar bombachos y prenda superior corta de Siven. [Neris](lethari/duna/neris/README.md) aprobada; conservar orejas redondeadas, hombreras con tecnología ancestral integrada y lanza independiente. Verificar continuidad y articulación de las hombreras. Las nueve hojas maestras están aprobadas; no equivale a rig terminado.

## Demanda de combate RB07 — 2026-12-08
Consultar [RB07-RIG-001 — orden de trabajo](RB07_RIG_REQUIREMENTS_V001.md). Producción visual autorizada por propietario. P0: primer pulso A20.S04, Tovan + Hilandera Negra; inventario, vistas posterior/frontal/conjunto, poses clave y cobertura antes de crear. P1 resto de pulsos; P2 generalización. Aplicar estándar vigente, anclas RB04 por cuadro, GIF real, preview 410x502 y QA. Devolver matriz de cobertura y estado por movimiento a RB07; no duplicar clips ni cambiar maestros. No autoriza firmware ni certifica clips.
