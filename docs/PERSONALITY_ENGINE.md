# Motor de personalidad y crecimiento v0.4 — propuesta para aprobación
Objetivo confirmado: crecimiento interno calculable y evolución de personalidad además de habilidades. Simulación de personaje ficticio, no evaluación psicológica del Guía.

## Tres capas
1. Identidad estable: raza, personaje base, pasado, motivación, temor, contradicción, tono; no borrar ni rerollear por reiniciar.
2. Rasgos lentos: cinco ejes bipolares 0–100 (guardar centésimas enteras 0–10000 para evitar deriva): confianza/desconfianza, valentía/prudencia, apertura al cambio/preferencia por lo conocido, cooperación/autosuficiencia, paciencia/impulsividad. Ningún extremo es universalmente bueno. Contexto define utilidad. No mostrar números como puntos morales; mostrar retrato y descripciones (aprende a confiar, se muestra más cauteloso).
3. Estado rápido: ánimo, fatiga y tensión; relaciones por NPC y recuerdos con IDs. Cambian por escena o descanso, no por tiempo real fuera de juego. No confundir miedo momentáneo con personalidad estable. Habilidad, equipo y conocimiento se gestionan en ejes separados.

## Actualización candidata determinista
Cada consecuencia AUTORIZADA produce evidencia por rasgo e en [-100,+100], peso w en [0,1] (p. ej. menor .25, relevante .5, transformadora 1). No usar intención del Guía ni clic repetido como evidencia; usar resultado vivido por Raider, incluida reacción propia. Tasa k=0.06 candidata. Para rasgo p en [0,100]:
d = k × w × (e/100) × (100-p si e>=0; p si e<0).
p' = clamp(0,100,p + clamp(-6,6,d)).
Guardar en centésimas y redondear una vez por evento; mismo redondeo y orden en ambos motores. Ejemplo p=30 confianza; e=+80 w=1: d=3.36, p'=33.36. Luego e=-60 w=.5: d=-0.60048, p'=32.76. Múltiples escenas pueden madurar; no un clic. Para cambios extremos, revisión narrativa por arco, no override de IA. Límite provisional de 6 puntos/rasgo por evento; no acumular efectos repetidos de mismo evento; no premiar farmeo. No deriva por ausencia. Relación con persona específica no es confianza general; puede cambiar más rápido. Rasgos positivos/negativos dependen del contexto y no son calificaciones morales.

## Influencia de decisiones
Reglas de escena definen requisitos duros (física, don, equipo, consentimiento) y relevancia contextual. Intención del Raider tiene prioridad narrativa. Calcular compatibilidad de opciones con rasgos (pesos definidos por autor), ánimo, vínculos, motivación y recuerdos; ejemplo candidato score = base + suma de pesos × (p-50)/50 + modificadores acotados. Pesos auditables, no inferidos por IA en ejecución. Preferir 3 respuestas autoradas: seguir, adaptar, rechazar con alternativa razonada. No impedir progresar por una personalidad. No usar azar oculto para deshacer agencia; si se necesita azar, semilla persistente de escena. Mostrar motivo antes/después y consecuencia. La IA solo verbaliza resultado autorizado y propone texto, no puntuaciones ni mutaciones.

## Estado / auditoría
RaiderProfile(id, base_id, backstory_id, traits, mood, relationships, gift_id, skill_mastery, gear, memories, narrative_flags, version). Event(id, scene_id, choice_id, actual_outcome_id, evidence, weight, before, after, rule_version, seed). Autoridad local para partida local, servidor transaccional para Círculo. Idempotencia, versión esperada, persistencia atómica, migraciones, historial acotado con checkpoint; nunca volver a aplicar al reproducir animación. Las evidencias y pesos se escriben en contenido validado, no por texto libre. Registrar razones al desarrollar; interfaz al usuario usa recuerdos y evolución cualitativa.

## Ejemplo de arco
Brann parte con confianza 30, cauteloso por una pérdida. El guardián escucha: confianza +3.36. Un engaño posterior la reduce a 32.76. Más tarde, otro Raider lo ayuda sin pedir recompensa; su confianza vuelve a crecer. Cuando cruza un peligro con un compañero, su respuesta puede pasar de 'voy solo' a 'necesito tu ayuda'. El temor original sigue presente; no cambia de raza ni de identidad. La animación/diálogo refleja ese hito. Evitar tratar cautela como fallo.

## Aceptación
- Reproducir el mismo historial produce mismo estado (centésimas y versión).
- Evento duplicado no muta; límites 0–100; eventos neutros no cambian rasgos; no evolución al dormir/estar ausente.
- Evidencias contradictorias pueden coexistir; ánimo breve no sustituye rasgos.
- Mostrar al menos dos reacciones razonables para una misma escena con perfiles diferentes; ninguna bloquea campaña.
- Probar secuencia larga de 100 eventos, extremos, migración y sincronización; comprobar ausencia de farmeo y cambios bruscos.
- Narrador no puede cambiar rasgos, equipo o recompensas fuera del motor. Validar cualitativamente con piloto; coeficientes, ejes y ritmo no aprobados aún.

## Adenda v0.5: casta e identidad
Casta confirmada como factor cultural. Añadir caste_id, culture_version y base_profile_id a identidad estable. Propuesta de arranque: p0 = clamp(0,100,50 + casta_offset + individual_offset + pasado_offset), con offsets acotados y definidos por autor; los valores son candidatos, no psicología real. Ejemplo paciencia: erudita +8, individual -5, pasado +4 → 57; no implica que todos los eruditos sean pacientes. La casta se usa una sola vez al inicializar, no se suma por cada escena. Propuesta offsets casta máximo ±8 por eje, individual ±15, pasado ±12; evitar que casta domine el carácter. Cultura puede aportar recuerdos, vocabulario, dilemas o conocimientos de contexto, no bloqueo universal de acciones ni puntuación de virtud. Mantener actualización por evidencia v0.4. Test: dos Raiders misma casta con distintos pasados pueden tener reacciones diferentes; dos castas pueden converger en un rasgo sin perder identidad. Ejes, offsets y fórmula pendientes. Ejemplos Brann previos son históricos, no protagonista actual.

## Adenda v0.6
Base de identidad por combinación raza/casta, no por raza sola. Añadir value_ids (2–3 prioridades narrativas), personal_goal_id, memory_anchor_ids, revealed_fact_ids; identidad estable, valores expresados y conflictos pueden madurar por acontecimientos autorizados. Valores no son puntos morales; en una escena el motor valora tensiones entre valores y contexto (p. ej. verdad vs proteger un secreto), no una decisión universal correcta. Perfiles candidatos en design/v06/character-catalog.json; vectores ilustrativos no son coeficientes aprobados. Casta elegida, don aleatorio persistente. No perfilar al Guía ni usar datos privados, inferencias o vulnerabilidades reales para moldear narrativa encubiertamente. IA recibe solo hechos ficticios autorizados, escena y revelaciones permitidas.

## Adenda v0.7 (prevalece)
Inicialización incluye raza/casta, trasfondo, azar persistente y tres preguntas de ficción. Fórmula, límites candidatos y privacidad en IDENTITY_V07. Las preguntas no perfilan al Guía; se usan para configurar al Raider con transparencia. El don se forja por IA con reglas cerradas según DON_FORGE_V07. Evolución por evidencia v0.4 se mantiene.

## Adenda v0.8
Tres respuestas autodeclaradas del Guía (valores, reacción a problemas, habilidad), no preferencias sobre cómo desea que sea el Raider. Influencia acotada y explícita; no diagnóstico, no inferir rasgos sensibles. El vector del Raider se deriva de etiquetas, no enviar respuestas crudas a IA. Evolución sigue por consecuencias del Raider. Pesos candidatos.

## Adenda v0.11 (baseline candidato)
RULES_V011 especifica centésimas, int64, redondeo, evolución, agencia y pruebas de referencia. Reemplaza ejemplos históricos y propuestas de cálculo ambiguas; no es aprobación de parámetros. Q1 valores, Q2 disposición, Q3 afinidad del don. Ver design/v011/rules.json.
