# Estándar rector de autoría narrativa RB03 — v006
Estado: aplicación editorial obligatoria a petición del propietario; formato técnico candidato, no modifica el reglamento ni el firmware. Aplica a toda narrativa de RUNE-BOY. Véase sección 9 para requisitos permanentes sección 10 para continuidad, sección 11 para crecimiento y sección 12 para segunda pasada literaria, sección 13 para narrativa de acción.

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

## 9. Requisitos editoriales permanentes (v002)
A solicitud expresa del propietario, este documento es lectura obligatoria antes de redactar, ampliar, corregir o adaptar cualquier aventura, narrativa, diálogo o guion de RUNE-BOY, incluso escenas pequeñas y textos generados por IA. No reemplaza decisiones de canon ni autoriza implementación. Si hay contradicción, aplicar decisiones explícitas del propietario y la versión vigente de los documentos rectores; registrar dudas sin inventar canon.

### Identidad literaria y tono
- Aspirar a calidad de novela de fantasía publicada: prosa hermosa, madura, precisa, inmersiva y original; nunca texto de misión genérico ni sensación de escritor principiante. Referentes de cualidades, no de imitación: profundidad, camaradería y viaje épico de El Señor de los Anillos; misterio, asombro y humor de Harry Potter; identidad y consecuencias mágicas de Terramar; maravilla y esperanza de Narnia; ambigüedad y motivaciones complejas de The Witcher; compañerismo de Dragonlance y contraste de vestigios con culturas vivas de Horizon Zero Dawn. No copiar frases, personajes, tramas, lugares ni estilo distintivo de autores.
- Tercera persona cercana al Raider: solo sensaciones, recuerdos reales, inferencias y hechos conocidos. Usar español natural, rayas de diálogo, subtexto, acciones y detalles sensoriales concretos. Evitar pseudoarcaísmo, exposición enciclopédica, frases grandilocuentes repetidas, clichés, moralejas explícitas y diálogos intercambiables. No confundir claridad técnica de los metadatos con simplificación de la prosa literaria.
- Cada NPC tiene deseos, contradicciones, oficio, relaciones y voz propia. El humor nace de la situación y el carácter; alternar peligro, belleza, silencio, descanso, pérdida y alegría. No reducir a las personas a instrumentos para entregar misiones. No asignar moral por raza/casta.
- Abrir con una imagen, acción o pregunta concreta; desarrollar una tensión con progresión y cambios de ritmo; llegar a una decisión significativa o clímax; cerrar con consecuencia y eco emocional. No terminar siempre en suspense ni resolver siempre mediante negociación; alternar rescates, combate por fases, laberintos, persecución, exploración, enigmas, viajes, festivales, relaciones y vida cotidiana. Algunas historias no requieren decisiones ni recompensas.
- Eldrath es una civilización viva con historia anterior al jugador. Integrar vestigios en paisajes y costumbres sin convertir cada misterio en tecnología ni revelar el origen de los Ancestrales, Trama o Guías. Ver WORLD_ATLAS_RB_MAP_V001, NARRATIVE_V010 y decisiones posteriores. Distinguir rumor, interpretación, evidencia y verdad reservada. Ningún nuevo nombre o región local es canon definitivo por aparecer en un guion.

### Agencia, continuidad y experiencia
- Raider autónomo, identidad de instancia (no personaje fijo), Guía invisible, intuiciones y poderes acotados según DUAL_AGENCY_V012 y reglas vigentes; jamás voz audible del Guía ni control directo del Raider. Expresar aceptación/adaptación/rechazo con motivación coherente, y escribir alternativas clásicas para resultados permitidos. Un resultado válido no equivale necesariamente a victoria.
- Escribir texto completo para todas las ramas mayores, desenlaces, decisiones secundarias relevantes, pausas y retornos; no dejar una opción como mero resumen. Para variantes por capacidad o contexto, especificar predicados y texto visible; si una posibilidad no está escrita ni validada, no habilitarla. Las elecciones presentan intención y riesgos previsibles, no spoilers. No presentar acciones imposibles. No exigir IA, don específico, red, segundo Guía o arma para ruta básica. Cooperación consentida, no penalizar ausencia real.
- Convergencia con memoria: conservar hechos, relaciones, promesas, descubrimientos, objetos, ruta, consecuencias y recuerdos emocionales. No borrar diferencias al converger. Guardar hechos históricos separados del estado actual. No asumir que un jugador hizo otra aventura: usar variantes condicionales y fallback sin esa memoria.
- Modo clásico tiene prioridad de calidad: textos completos y rutas escritas, sin necesidad de generación. IA opcional limitada a expresión de resultado validado, hechos conocidos y voz; no cambia estado, reglas, costes, recompensas ni secretos. No enviar información privada ni perfiles del Guía. En error, fallback escrito.
- UX: preservar manuscrito completo y paginar por oración o unidad de sentido en 410×502 (20–35 palabras como referencia, no cuota rígida); dos acciones grandes visibles por página según NARRATIVE_V010. Lectura manual y reanudable. No forzar elecciones cada pantalla. No depender del audio o del color para entender una acción.

### Plantilla mínima de entrega por aventura
1. ID, título, revisión, estado y fuentes de canon consultadas.
2. Región aprobada, localidades/IDs existentes o candidatos claramente separados, entrada y requisitos, objetivos y riesgo, NPC con motivación, voz y rol.
3. Manuscrito completo por escena: narrador, diálogo, acciones, ritmo, intención del Raider; variantes explícitas para opciones relevantes y resultados.
4. Tabla de transición origen/opción/condición/texto de salida/destino/efecto. Declarar terminales, pausas, reanudación y retornos. Si se usan IDs abreviados, indicar equivalencia inequívoca. Registrar encuentro por fases y fallback si procede.
5. Memoria: hechos únicos, estado material, relación, recuerdo, condición de reaparición; cambios de mapa e inventario solo autorizados. Registrar retornos escritos. No duplicar recompensas por reintento.
6. Cues visuales y sonoros, lista de necesidades para RB01/RB02/RB04; distinguir recurso existente, reutilizable, propuesto y no producido. Secretos de autor separados.
7. QA: revisión de continuidad, grafo, ramas completas, accesibilidad, voces, modo clásico y cooperación; declarar pendientes y no afirmar pruebas no ejecutadas.
8. Publicar MD en biblioteca RB03, actualizar índice de volumen y README cuando cambie estado; registrar decisiones relevantes. GitHub fuente oficial. Drive solo si aporta valor o es necesario para transferencia; no duplicar Markdown por rutina. Verificar lectura remota y conservar revisiones mediante Git.

### Puerta de calidad editorial antes de incorporar
Aplicar la rúbrica de VOICE_V010 y NARRATIVE_V010 (claridad, voz, continuidad, emoción, ritmo, agencia, belleza/precisión y accesibilidad). Objetivo candidato mínimo 4/5 por dimensión, cero contradicciones críticas, elecciones falsas, rutas sin salida involuntaria o spoilers. No declarar aprobado por el dueño, probado en placa o compilable por una autoevaluación. Revisar repeticiones de estructuras, voces, desenlaces, frases y conflictos entre aventuras: una colección de pactos o retiradas no basta para una saga épica. Cuando el guion no alcance el estándar, corregirlo; la revisión técnica y humana son etapas distintas.

Ejemplo débil: «El héroe llegó a la aldea. Había un monstruo. Ayudó a los habitantes y ganó una recompensa». Ejemplo orientativo: «El pan seguía en el horno cuando sonó la campana. La panadera apagó el fuego y le tendió a [R] las llaves de la bodega. —Si vuelves antes que yo, reparte lo que quede. No cobres a los pequeños». La segunda escena ancla lugar, urgencia, voz, relación y acción sin explicar al lector qué debe sentir.

## 10. Control transversal de coherencia (v003)
Aplicar obligatoriamente [CONTINUIDAD_NARRATIVA.md](CONTINUIDAD_NARRATIVA.md) antes de escribir y publicar cada lote. Revisar ambiente, configuración, mapa, historia, identidades, relaciones, estado, lenguaje, reglas vigentes y coherencia de día/noche. Añadir al registro evidencia y pendientes por aventura; si falta un nodo o recurso, declararlo candidato y no habilitarlo por texto. Separar revisión documental de validación de motor, arte y placa. El estándar editorial anterior sigue vigente; no aprobar canon por inferencia.

## 11. Crecimiento orgánico y riqueza emocional (v004)
Requisito del propietario: historias ricas en contenido y palabras que aporten crecimiento sin abrumar; mantener el estilo literario acordado. Mostrar el aprendizaje mediante acciones, consecuencias, relaciones, símbolos recurrentes, silencios y cambios de conducta. Incluir reflexiones o frases memorables cuando la escena las merezca, no por cuota ni en cada diálogo. Evitar sermones, moralejas explícitas, lenguaje de autoayuda, repetición de máximas, diagnósticos o adaptación a vulnerabilidades del Guía. Un personaje puede aprender parcialmente, disentir, equivocarse otra vez o elegir otro camino. No hacer del crecimiento moral una condición de victoria, un requisito para obtener poderes ni un cambio de rasgos por texto. El motor autoriza cualquier evolución mecánica según sus reglas. Mantener riqueza del manuscrito, ritmo variado y paginación accesible sin saturar pantalla. Para arcos personales consultar [biblioteca y contrato de crecimiento](arcos/README.md); respetar identidad persistida y no imponer el mismo pasado a todos los miembros del arquetipo. Cotejar CONTINUIDAD_NARRATIVA antes de incorporar; canon y QA técnica separados.


## 12. Segunda pasada literaria obligatoria (v005)
El propietario indica que la estructura y los temas gustan, pero la narrativa todavía debe mejorar. No basta con cumplir el grafo y presentar diálogos correctos: aspirar a prosa de novela fantástica original, con atmósfera, tensión, profundidad, carácter y belleza sin abrumar. El v004 y la continuidad siguen vigentes.
- Separar dos trabajos: primero escribir una escena como manuscrito autónomo, luego integrar controles de estado y opciones. En cada variante, distinguir texto visible y control de autor; ningún condicional, ID o instrucción técnica debe aparecer en pantalla. Mantener todas las ramas escritas, no convertirlas en sinopsis.
- Abrir con situación, imagen o detalle concreto que tenga relación con el conflicto. Usar sonidos, materiales, gestos, costumbres y objetos que correspondan al lugar y a sus habitantes; evitar decorar con adjetivos genéricos o inventar geografía, clima, especies y efectos no aprobados. Cada descripción tiene función.
- Dar al personaje un deseo y una resistencia; construir progresión dramática y consecuencias perceptibles. Alternar pausas, urgencia, humor, ternura, peligro y asombro. No resolver siempre con conversación, pacto, retiro o una frase sabia. Evitar estructuras y frases repetidas entre arcos.
- Diálogo con subtexto: cada interlocutor tiene interés, voz y límites propios. Puede esquivar preguntas, contradecir, bromear o callar. Mostrar cambios mediante acciones y detalles recurrentes (una llave, un cuenco, un gesto), no explicar inmediatamente su significado. No todos los NPC hablan como mentores ni todos los capítulos enseñan una lección.
- Ritmo de lectura: variar longitud de frases, reservar líneas breves para momentos de peso y evitar la fragmentación artificial. La paginación de dispositivo se hace después, por unidades de sentido; no reducir el manuscrito a 20–35 palabras totales por escena ni añadir relleno para cumplir una extensión.
- En la revisión final, leer únicamente la prosa visible de cada ruta como una historia: ¿se entiende la acción, se reconoce al hablante sin su etiqueta, se siente el lugar, cambia algo de significado y el cierre merece permanecer? Si falla, reescribir antes de declarar listo. Luego volver a validar canon, permisos, estados, grafo y recursos. No atribuir una puntuación aprobada sin revisión humana.
- Aplicar también al catálogo anterior de forma gradual, priorizando escenas fundacionales, clímax, reencuentros y cierres. Mantener la historia y los IDs ya registrados salvo corrección de continuidad explícitamente documentada. La publicación de una revisión literaria no certifica canon, compilación ni experiencia física.
Ejemplo de revisión v002: en P04, el silencio tras cerrar el refugio sustituye una explicación abstracta de culpa; en P05, el cuenco agrietado y la jarra de Ivala permiten mostrar el conflicto entre ritual y cuidado. No reutilizar esas imágenes como fórmula obligatoria en otros protagonistas.


## 13. Acción épica e interactividad (v006)
Requisito del propietario: agregar aventuras con mayor acción, luchas, batallas épicas, exploración de cuevas y criaturas, más participación interactiva. Mantener riqueza literaria y continuidad; una aventura de combate no necesita la misma profundidad reflexiva de un arco personal. Aplicar [Volumen IV](VOLUMEN_IV.md) como referencia de escritura y [ENCOUNTERS_V012](../../ENCOUNTERS_V012.md) como reglas candidatas vigentes; no sustituirlas.
- Antes de peligro: construir ambiente, motivo, escala, presagios y objetivo. Durante acción: frases más breves, verbos concretos, amenaza visible, urgencia, diálogo motivado y consecuencias perceptibles. Alternar momentos intensos y respiración. No obligar moraleja, negociación o reflexión tras cada lucha.
- Escribir encuentros menores, jefes, hordas, duelos, persecuciones, laberintos, rescates y escapes variados. Cada pulso presenta una situación nueva, decisiones distintas y resultado escrito para éxito/fallo, intervención compatible, observación, retirada/derrota y reanudación. No garantizar victoria por sugerencia, no usar decisiones falsas; separar anuncio y resultado. Derrotar adversario es resolución legítima si motor lo confirma, no confundir con ahuyentar, contener o escapar.
- Mantener autonomía Raider y Guía invisible. Una intervención local por pulso (estrategia O poder O observar), asistencia externa según ENCOUNTERS/CIRCLE. No exigir pulsaciones rápidas, tiempo de reacción, red, IA, don, arma o compañero para rutas ordinarias; permitir defensa y escape válidos. Persistir antes de animar, no avanzar sin usuario en pausa. Sin derrota destructiva por ausencia, sin muerte permanente por defecto. Sin IA: guion completo.
- Diseñar posiciones, objetivos, fases, ventanas de ataque, rutas y cambios de amenaza según affordances del motor. Registrar recuento, rescate, amenaza, recursos y resultado por separado. No crear mecánica, daño, costes, botín, poder o mapa por prosa. Incluir checkpoint y recuperación explícitos; no habilitar encuentro sin salida ordinaria comprobada. No obligar a conseguir pista de saga por vencer jefe. Separar guiones y controles, cues audiovisuales reutilizables y paginado 410×502; evitar gore, audio/color como única señal. 
- En revisión literaria, leer cada ruta como secuencia de acción: ¿se entiende la amenaza antes de elegir? ¿el ritmo y la voz cambian con la situación? ¿la resolución se siente ganada? Luego verificar condiciones, fases, transiciones, variantes y presencia. Rutas y recursos nuevos siguen candidatos. No afirmar motor, animación, rendimiento ni prueba física por escribir el guion.

## 14. Revelación visual de criaturas — mandato del propietario #280 (2026-12-15)

**Norma vigente:** cada bestia existente y futura tiene una ilustración original de revelación propia, arte separado del sprite, integrada en el contexto de su primera aparición. RB05 custodia identidad/producción; RB07 valida composición Watch-First; RB11 integra arte exacto; RB03 selecciona el momento narrativo y si corresponde pre-revelación. No exigir combate para revelar fauna neutral, ni convertir entidades o adversarios humanoides en monstruos por clasificación técnica. La cobertura material se controla en el inventario RB05; esta sección no crea otro catálogo ni sustituye manifiestos, hashes o estados. #280 no autoriza nuevas aventuras, reglas ni activación de escenas futuras.

- **Revelación:** usar imagen dedicada 410×502 (sin textos ni botones incrustados) conforme a identidad exacta, entorno y percepción de la escena. Mostrar al descubrir la criatura, antes de la primera decisión de combate si aplica, nunca antes de que el jugador la conozca. Si es grupo, respetar número visible y alcance de su identidad sin crear individuos/especies nuevas. Fauna ambiental puede tener arte en bestiario sin pantalla obligatoria de interrupción. Un recurso aprobado no se regenera.
- **Pre-revelación:** solo si el guion ofrece un momento anterior distinto con información sensorial limitada y valor de suspense. Puede ser una imagen, pero no todo sonido/sombra requiere ilustración. No usar la misma plantilla de dos imágenes en todas las bestias. Solo Hilandera tiene secuencia de dos ilustraciones explícitamente solicitada y definida hoy; las otras posibilidades de abajo son notas de autor para revisar cuando se implemente la escena, no encargos de producción ni permiso de ampliar el juego.
- **Recepción y reproducción:** preservar la fuente y SHA exactos, decisión del dueño y estado candidato/aprobado por separado. Cursor local por sesión y encuentro/escena confirmado; avanzar solo al toque o salto explícito, no al render. Recarga reanuda el beat pendiente, no repite el ya visto. No crear evento de juego, coste, recompensa o daño por mostrar ilustración. Si el recurso falta o no es elegible, mantener lectura/escena autorizada sin fingir cobertura; no usar sprite agrandado como sustituto permanente. Encuentros repetidos no obligan a ver introducciones en cada pulso.
- **Producción:** comenzar por bestias que ya tienen uso autorizado (Hilandera A20); luego los maestros existentes según orden RB10 y custodia RB05. Una revelación aprobada de una criatura no aprueba otra, ni sus poses. No repetir ilustración de Hilandera #192 ni pre-reveal #253. Mantener #89/#90 separados; un PNG no certifica descenso ni combate.

### 14.1 Contextos de revelación ya escritos (referencias de autor, no orden de implementación)

Corte de inventario `RB05_BESTIARIO_INVENTARIO_V002.md`: 14 registros de categorías 1–6 (incluye una entidad indeterminada y un jefe humanoide, cuyo alcance artístico confirma RB05/RB10). Otros NPC y combatientes de categoría 7–9 no se convierten en bestias por este mandato. Si el inventario se amplía, añadir contexto al manuscrito correspondiente y aplicar esta regla, no duplicar el catálogo.

| ID / identidad | Escena y cita de aparición | Dirección de la imagen de revelación | Pre-revelación |
|---|---|---|---|
| RB05-004 · Guardián del puente | [3](../../PILOT_V010.md) · «De entre las aguas se levantó una figura enorme» | Figura mineral emergiendo del río al pie del arco; preservar corona de raíces, grieta y dos luces. No combate ni ataque inventado. | Posible en futuro piloto: piedra que respira, antes de que emerja la figura; no producir todavía. Fuente: «Al pie del puente, la piedra respiró.». |
| RB05-008 · Bestia bajo las raíces | [01](RB-A02-bestia-raices.md) · «Entre dos raíces apareció una criatura de lomo ancho, cubierta de líquenes.» | Arboleda, criatura atrapada por una pata bajo arco de metal; amenaza defensiva, no depredación ni ataque deliberado. | Posible al implementar A02: suelo bajo musgo que parece respirar; no producir todavía. Fuente: «[R] vio que el suelo, bajo el musgo, se levantaba y bajaba.». |
| RB05-013 · Vestigio de la cripta | [02](RB-A05-puerta.md) · «En el centro del salón había una esfera opaca.» | Sala de placas y esfera con luz; entidad indeterminada, no dibujar cuerpo o rostro de la voz. | No. Entidad por capas; confirmar con RB05 si se cataloga como bestia antes de aplicar producción obligatoria. |
| RB05-020 · Ave pequeña de Sylvar | [A07.S01](RB-A07-jardin-gigantes.md) · «Un aleteo breve recorrió las copas.» | Ave pequeña de plumas verdes y cola brillante entre hojas, presencia ambiental; no inventar encuentro hostil. | No; descubrimiento breve, no interrumpir exploración con dos pantallas. |
| RB05-021 · Ave grande de Sylvar | [A07.S02](RB-A07-jardin-gigantes.md) · «En ese instante una sombra descendió desde las ramas.» | Ave de plumón oscuro con alas abiertas que ocultan luz; actitud defensiva, parentesco no confirmado. | No por ahora; la sombra y descenso son el mismo beat de descubrimiento, sin exigir pantalla previa. |
| RB05-025 · Centinela sin nombre | [A08.S02/S03](RB-A08-nombres-hierro.md) · «Formaban un semicírculo alrededor de una figura inmensa, inmóvil, cubierta de costras oscuras.» | Figura entre yunques de galería; grabados y costras, luz ocular según maestro y etapa. No reutilizar Centinela A15. | No; S02 ya muestra figura, S03 activa amenaza, no repetir revelación por pulso. |
| RB05-032 · Criaturas de lomo bajo de Ashkar | [A10.S02](RB-A10-lluvia-ceniza.md) · «Tres figuras de lomo bajo aparecieron entre las cortinas de agua.» | Acechadores según identidad validada por RB05; lluvia y carro. Grupo según estado; no confirmar motivación alimentaria. | No; el silbido es cue ambiental del mismo descubrimiento. |
| RB05-049 · Centinela de las Cenizas | [A15.S02](RB-A15-fortaleza-sin-alba.md) · «Una luz roja atravesó el patio, y de la sombra salió una figura de metal negro, tan alta como el arco.» | Patio, puerta entreabierta, figura oscura y ceniza; mostrar identidad exacta, no daño ni ataque ya resuelto. | No por ahora; luz roja y figura forman entrada única. |
| RB05-050 · Siluetas de brasas | [A15.S04](RB-A15-fortaleza-sin-alba.md) · «Entre las columnas se encendieron tres siluetas de brasas.» | Oleada de brasas en columnas; cantidad visible según evento, no fijar origen ni especie. No sustituir con Centinela. | No; revelación una vez cuando aparezca familia, no en cada oleada ni pausar artificialmente pulso. |
| RB05-055 · Hilandera Negra | [A20.S03](RB-A20-reina-hilos-negros.md) · «Después apareció el cuerpo, cubierto de pelos negros, y una hilera de ojos que devolvían puntos de luz.» | Cámara C con piedra/seda, full reveal exacto #192 aprobado, no regenerar. | Sí, solicitada y definida por propietario #89. #253/#257/#259: pre-reveal candidato con recepción verificada y aprobación pendiente. Mantener fallback y cursor local. |
| RB05-060 · Capitán del Cordón Rojo | [A21.S02](RB-A21-campana-tejados.md) · «Detrás apareció una figura con un escudo marcado por una franja de tela roja.» | Adversario en plaza, escudo marcado; respetar maestro y equipo elegible. No presentarlo como especie monstruosa. | No. RB05/RB10 confirman si jefe humanoide entra en cobertura de revelación; contexto listo sin equipar armas nuevas. |
| RB05-066 · Criaturas moteadas de caravana | [P02.C2.S02](arcos/RB-P02-guardiana-caminos-perdidos.md) · «[R] vio primero un lomo moteado; luego, otro.» | Camino y arbustos, dos individuos solo en escena confirmada; no reutilizar identidad A07/A10 como especie. | No por ahora; aparición conjunta y aviso de Yara dentro del encuentro. |
| RB05-089 · Quebravientos | [A22.S03](RB-A22-caceria-quebravientos.md) · «La criatura salió de detrás de los pilares con el lomo encorvado y las placas oscuras cubiertas de arena.» | Cuadrúpedo, placas naturales oscuras y dos cuernos irregulares según maestro; pilares y polvo, no embestida ejecutada. | Posible al implementar A22: cuernos en polvo antes del cuerpo; no producir todavía. Fuente: «Del polvo emergió primero un cuerno. Después el otro.». |
| RB05-094 · Corredores de Sombra | [A25.S02](RB-A25-noche-ultimo-farol.md) · «Una silueta larga salió de entre las plantas, atravesó el borde del sendero y se detuvo bajo otro farol.» | Huertos nocturnos y farol; silueta de lomo bajo/patas largas según identidad futura validada. No afirmar causante de caída del farol. | No por ahora; farol caído y grito son ambiente anterior, no pre-revelación de criatura obligatoria. |

### 14.2 Verificación de continuidad y alcance

Cotejo automatizado: 14/14 IDs de categorías 1–6 del inventario v002, 14/14 citas de revelación y 4/4 citas de percepción previa localizadas literalmente en las fuentes (el nombre de instancia se adapta por mecanismo vigente). La elección de encuadres es dirección editorial, no evidencia de inspección gráfica ni autorización de pose. No se han producido binarios, actualizado Drive ni ejecutado navegador/placa. Las referencias son válidas para revisar producción artística, no para habilitar rutas antiguas automáticamente. A20 #257 mantiene el contrato de las dos imágenes y #90 la entrada condicionada. El texto de las criaturas futuras no se expone al narrador antes del encuentro. Inventario y cobertura material completos son responsabilidad de RB05; #280 no se cierra con esta sección.
