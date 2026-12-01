# RB03 · Volumen II — Allí donde termina el mapa
Revisión 001 · 2026-12-01 UTC · Guiones de papel en expansión, no firmware.

## Identidad y orden
El volumen amplía Eldrath fuera de la Encrucijada. No obliga a terminar A01–A05 antes de salir; las regiones se habilitan solo cuando mapa, viaje y descubrimiento sean válidos. Las historias pueden jugarse en orden libre, sin anticipar secretos. No introducir conexión causal entre todos los vestigios ni resolver el origen de la Trama.

| ID | Guion | Región del atlas | Familias de desenlace | Estado |
|---|---|---|---|---|
| A06 | [El invierno de las campanas](RB-A06-invierno-campanas.md) | Cumbres de Aethor | señales, expedición (dos variantes), refugio pendiente | escrito |
| A07 | [El jardín de los gigantes](RB-A07-jardin-gigantes.md) | Bosque de Sylvar | recolección parcial, reserva, desacuerdo | escrito |
| A08 | [Los nombres del hierro](RB-A08-nombres-hierro.md) | Tierras de Drakhar | galería asegurada, copia, retirada | escrito |
| A09 | [La ciudad que amanece dos veces](RB-A09-ciudad-dos-amaneceres.md) | Bastión de Valdren | horario, inspección, desacuerdo | escrito |
| A10 | La lluvia sobre la ceniza | Yermos de Ashkar | pendiente | concepto |
| A11 | El faro bajo las aguas | Marismas del Velo | pendiente | concepto |
| A12 | El reino de las ventanas cerradas | Reino del Ocaso | pendiente | concepto |
| A13 | La cosecha de las estrellas | Valle de Lunareth | pendiente | concepto |

Cuatro guiones nuevos, doce familias de desenlace (la expedición A06 tiene dos variantes escritas), no contar aplazamientos ni retornos como desenlaces extra.

## Contrato de integración entre disciplinas
| Aventura | Escenarios candidatos (no nodos aprobados) | Personajes y actores | Cues / arte requerido |
|---|---|---|---|
| A06 | Tres Campanas, refugio de la Ladera, Paso del Cuervo | Edran, Ilea, Sorel, vecinos | nieve, lámparas, campana, cuerdas, refugio |
| A07 | Aldea de los Sauces, Huerto de las Copas, Claro del Durmiente | Vela, Odrim, Nima, ave del dosel | hojas, alas, sombra, cesta, plano |
| A08 | Forja de las Tres Brasas, Sala de los Yunques, Galería del Hierro Dormido | Meran, Dalia, Varek, centinela | chispas, martillo, celosía, centinela por fases |
| A09 | Plaza del Primer Sol, Mirador de las Grullas, Pasaje de los Postigos | Hessa, Alis, Teren | plaza en dos luces, lámina, banderas, sombras |

RB02: aprobar localidades, asignar IDs de nodo y aristas; verificar viaje de entrada, salida y refugios. No se modifica el grafo regional actual. RB01: asignar diseños y animaciones con escala y estilo vigentes; no presumir raza/casta de NPC. RB04: vincular técnicas y poderes a efectos y affordances realmente autorizados. No crear costes, daño, cooldowns ni resultados por texto. Usar fondos/capas reutilizables y estados discretos para ahorrar recursos. Ningún cue es un asset entregado.

## Continuidad y memoria
- A06: a06_signal_contact, a06_contact_retreat, a06_expedition_contact, a06_search_pending; a06_party_home requiere retorno visible. Recordar estado de cuadrilla y ruta.
- A07: a07_partial_harvest_pact, a07_reserve_pact, a07_dispute_pending; los efectos materiales y el recuerdo histórico se separan. Eco opcional de A02 con hecho real.
- A08: a08_gallery_secured, a08_shared_attribution_inquiry, a08_inquiry_pending; el cierre no certifica seguridad permanente. Copias no prueban autoría.
- A09: a09_market_schedule_pact, a09_mirador_review_pending, a09_schedule_dispute_pending; el horario ficticio no cambia el del dispositivo. Eco opcional de A04 con hecho real.

No inferir efectos de un hecho ausente ni dar por resuelto un conflicto durante ausencia del jugador. El motor futuro valida las transiciones y guarda efectos de manera idempotente. Los IDs son candidatos hasta normalizar registro. Cada guion tiene texto de salida, consecuencias y retorno; las rutas abstractas de emergencia requieren diseño cartográfico y pruebas antes de ejecutar.

## QA y estado
Revisión de papel: cuatro regiones cotejadas con WORLD_ATLAS_RB_MAP_V001, narrativa tercera persona, Guías invisibles, sin revelar origen de vestigios, entradas independientes, rutas sin IA/don/segundo jugador y estados pendientes. No se realizaron pruebas del motor ni del dispositivo. Faltan revisión de canon por propietario, arquetipos y concordancia, definición de rutas, catalogación de NPC/arte, balance de encuentros, paginación y verificación exhaustiva de condiciones. A10–A13 permanecen conceptos.
