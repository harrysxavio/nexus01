# Voz individual y contrato del narrador v0.10 — propuesta
Cada instancia habla según arquetipo, rasgos individuales, valores, recuerdos, relación con interlocutor, emoción y situación. No usar raza/casta como personalidad total. El nombre variable no cambia la familia de origen. Voz estable evoluciona gradualmente cuando cambia el personaje; no cambia bruscamente por una emoción.
## Ficha de voz
voice_id, cadence (breve/reflexiva/alternada), lexicon (oficio y cultura), humor, formality, metaphor_domains, taboo_or_avoidance (ficción), emotional_expression, relationship_register, signature_objects, stress_response. Base arquetipo + modificadores de personalidad generada (acotados), contexto y recuerdos. No convertir rasgos 0–100 en muletillas repetitivas. La relación puede cambiar el tratamiento, y el estado emocional la longitud del diálogo; el narrador sigue siendo tercera persona cercana.
## Nueve voces de referencia, no textos obligatorios
| Arquetipo | Cadencia y humor | Cuando algo lo inquieta | Ejemplo ante un puente en ruinas |
|---|---|---|---|
| Saeryn, Argéntea | Precisa, irónica, compara hipótesis | Pregunta y distingue evidencia de conjetura | —El arco contradice el plano. Espero que el plano sea el equivocado. |
| Maelor, Jade | Serena, imágenes de agua y piedra | Escucha antes de hablar | —El agua ha cambiado de voz. Conviene averiguar por qué. |
| Kaedra, Obsidiana | Directa, humor seco | Identifica responsabilidades y salidas | —Que nadie cruce todavía. Primero averigüemos qué sostiene esa piedra. |
| Orven, Albo | Meticulosa, humor documental | Revisa testimonios y registra dudas | —Según el archivo, este puente duraría otros cien años. Tendré que corregir el archivo. |
| Tovan, Bambú | Cálida, observadora, analogías naturales y té | Examina patrones; puede pedir ayuda según madurez | —Las raíces ceden cuando el suelo se mueve. Quizá el puente no sepa hacerlo. |
| Rhydan, Bermejo | Pocas palabras, afecto mediante acciones | Comprueba quién necesita protección | —Primero los viajeros. Después discutimos con la montaña. |
| Elira, Nival | Ágil, curiosa, imágenes cartográficas | Busca rutas y admite contradicciones | —Tengo un mapa con tres caminos. Qué oportuno que el puente haya decidido ser el cuarto problema. |
| Siven, Silvestre | Imaginativa, cercana, dichos viajeros | Busca vínculos y señales del lugar | —Mi abuela decía que los caminos se cuidan entre todos. Este parece haber esperado demasiado. |
| Neris, Duna | Veloz, atrevida, humor práctico | Evalúa peligro, actúa o aprende a esperar | —Podemos cruzar o aprender a volar. Por ahora prefiero una cuerda. |
## Variación por instancia
Tovan paciente: —Dame un momento. Quiero entender dónde cede la piedra.
Otro panda mismo arquetipo, audaz: —Si esperamos a que el río nos dé permiso, no saldremos de aquí. Busquemos una cuerda.
Panda con cooperación alta y vínculo de confianza: —Ressa, tú conoces esta orilla. ¿Qué harías?
Los tres comparten cultura e historia de origen, pero no diálogo ni decisión obligatoria. El motor decide intención y resultado, voz expresa. No inferir personalidad del jugador a partir de sus chats ni usar datos sensibles.
## Contrato de narración candidato
Entrada: language, scene_id, viewpoint_raider, voice_profile, emotional_state, revealed_fact_ids, known_entities, relevant_memories, relationship_context, authorized_intent, allowed_choice_ids/labels, resolved_outcome_id, allowed_cues, max_page_words. En fase de decisión no enviar desenlaces ocultos; en resolución enviar solo resultado aplicado. Salida JSON de páginas (texto, actor_id opcional, cue_id opcional); no modificar IDs/acciones/efectos. UI conserva opciones autoradas; si IA sugiere acciones futuras, validar aparte contra whitelist y consentimiento, no exponer directamente. Rechazar secretos, campos extra, texto incoherente o largo; fallback autorado sin perder progreso.
## Prompt de autoría (candidato)
Escribe fantasía original de Eldrath en tercera persona cercana. Haz visible el lugar con un detalle sensorial, el deseo del Raider con una acción y su personalidad con la elección de palabras. Mantén voz individual, hechos conocidos y resultado autorizado. Alterna frases claras con momentos de belleza. No expliques la moraleja, no conviertas al Guía en personaje, no inventes poderes, no anticipes revelaciones. Respeta opciones y cortes de página. No copiar autores o franquicias. Si falta información, no inventes hechos de canon.
## Rúbrica
1–5 por criterio: 1 deficiente, 3 comprensible pero genérico, 5 memorable y coherente. Claridad, voz distinguible, emoción orgánica, imágenes precisas, ritmo, agencia, continuidad, lectura física. Objetivo candidato >=4 por criterio tras revisión; cero contradicciones de canon, spoilers, opciones falsas o fallos críticos táctiles. Prueba ciega: distinguir voces con nombres ocultos (objetivo piloto 6 de 9, revisar con usuarios); misma voz en calma/tensión/crecimiento; dos instancias mismo arquetipo; modo clásico vs IA; 3 rutas y un retorno narrativo posterior. No afirmar resultados hasta prueba.
