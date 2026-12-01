# Rig Lab — Guía de entrada de personajes (RB01)

Guía operativa para rigs y animaciones de Rune-Boy. La versión registrada en GitHub es la referencia versionada; esta copia está en Drive para consulta junto a los personajes.

Fuente versionada: https://github.com/harrysxavio/nexus01/blob/main/design/characters/RIG_LAB_HANDOFF.md
Commit de origen: 544201ddc687b3957d540da78c51c671566245a5
Estándar de movimiento acordado: PR #1, docs/CHARACTER_RIG_STANDARD.md v0.20. No modificar ese PR para aplicar sus reglas.

## Orden de lectura
1. AGENTS.md.
2. docs/CHARACTER_CREATION_STANDARD.md y docs/ART_BIBLE_V013.md.
3. docs/CHARACTER_RIG_STANDARD.md y .agents/skills/rune-boy-character-rig/SKILL.md.
4. Índice de personajes, README del personaje, ACTIVE_ASSETS.md, manifiestos y QA vigentes.
5. Archivos aprobados reales en Drive: maestros en reference/, fuentes, base/sprites, rig reproducible y GIF/QA anteriores. GitHub contiene principalmente reglas y metadatos; no asumir que un binario está allí.

## Regla de movimiento v0.20
- Movimiento primario que cambia silueta, apoyo/peso, escorzo, perspectiva u oclusión (caminar, sentarse, levantarse): poses corporales completas, guiadas y comparadas con el maestro aprobado. No simularlo arrastrando o rotando recortes de la pose neutral.
- Movimiento secundario corto (respiración sutil, parpadeo, pelo/capa): rig de recortes solo si superficies ocultas, solapes y máscaras cubren las uniones.
- Se permite enfoque híbrido. No redibujar libremente ni alterar identidad, proporciones, ropa o paleta. Pies y pelvis quedan estables al respirar; la caminata alterna apoyos con transferencia de peso. Sentarse/levantarse son transiciones con contactos, no loops invertidos automáticamente.

## Alcance y catálogo común: los tres Ursak
Tovan, Orven y Rhydan tendrán el mismo catálogo de movimientos. El movimiento se construye y valida por fases: primero Tovan como piloto del método, luego el mismo clip se adapta y valida para Orven y Rhydan antes de pasar a la siguiente fase. La apariencia, proporciones, vestimenta y props siguen siendo propios de cada personaje; no se fuerza un rig idéntico.

### Fase 1 — locomoción
1. standing_idle (loop de respiración sutil y balance natural).
2. walk (loop con alternancia clara de apoyo y transferencia de peso).
3. run (loop).

### Fase 2 — posturas y descanso
4. sit_down (transición).
5. seated_idle (loop).
6. stand_up (transición).
7. lie_down (transición).
8. sleep (loop).

### Fase 3 — actividades e interacción
9. interact.
10. read.
11. write.
12. listen.
13. meditate.
14. eat.
15. drink.

### Fase 4 — acciones
16. attack.
17. defend.
18. cast.
19. hit/impact.
20. recover.
21. celebrate.

Cada personaje recibe los 21 movimientos. Los props (por ejemplo, códice, asiento, taza, comida o arma) mantienen anclajes separados; si el objeto no corresponde a la acción del personaje, se conserva el mismo ID de movimiento y se usa su variante visual apropiada sin cambiar el catálogo.

## Proceso de cada fase
1. Resolver maestro aprobado, base técnica vigente, hash, escala, landmarks y vacíos para el personaje.
2. Crear el clip piloto en Tovan con poses completas cuando cambie la silueta y rig de recortes solo para movimiento secundario seguro.
3. Mostrar un GIF real por movimiento y por personaje, además de composición 410×502; revisar 96×112 a escala entera, sin suavizado. Comprobar anatomía/cabeza/vestimenta, continuidad, píxeles, transparencia, recorte y contactos. En loops, inspeccionar el cierre entre último y primer cuadro.
4. Corregir fallos y validar el mismo movimiento en Orven y Rhydan. No avanzar a la fase siguiente hasta completar la revisión visual de los tres personajes de la fase actual.
5. Los GIF son pruebas, no assets de producción. Solo después de aprobación visual para cada clip preparar spritesheets, metadatos y QA de producción, y publicar en rutas correspondientes de Drive y GitHub. No iniciar firmware/backend.

Mantener por separado aprobación artística, QA anatómico, aprobación del rig, aprobación de cada clip y publicación.
