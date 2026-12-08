# RUNE-BOY · Crónicas de la Hermandad
## RB03 — Cuaderno de aventuras: Las cosas que permanecen
**Revisión 001a · 30 de noviembre de 2026 (Chile) · Aprobación del propietario para registro de las aventuras; preproducción narrativa.**

Documento de autor. Contiene desenlaces y secretos que no deben aparecer en el mapa ni en el contexto del narrador antes de su descubrimiento. No reemplaza `docs/PILOT_V010.md`, `docs/NARRATIVE_V010.md`, `docs/WORLD_ATLAS_RB_MAP_V001.md` ni las reglas vigentes. No constituye firmware ni canon aprobado. Los nombres nuevos son candidatos a canon; las ampliaciones de las ramas y los IDs técnicos son propuestas sujetas a QA. Referentes: profundidad histórica, maravilla, humor, amistad, ambigüedad moral y aventura de fantasía épica; voz y universo propios.

## Arquitectura literaria

El primer ciclo, **Las cosas que permanecen**, empieza después o alrededor del piloto *El puente de las mil luces*. Su pregunta secreta es si todo lo que puede recordarse merece conservarse y quién tiene derecho a decidirlo. No se plantea al lector como moraleja. Las historias funcionan también por separado. El mundo conserva la belleza cotidiana de una civilización viva, con restos de otra era integrados en sus usos y paisajes. La Trama no se explica como tecnología; la relación entre ambos sigue abierta.

- Narrador: tercera persona cercana a la perspectiva del Raider. `[R]` representa su nombre; adaptar concordancia a identidad. El Raider nunca oye al Guía ni conoce su existencia. El Guía sugiere una intención o apoya con poderes compatibles; el Raider actúa con criterio propio. Las opciones son sugerencias, no órdenes ni garantías.
- Canon y estados: respetar los tres desenlaces del puente, nombres existentes, rutas conocidas/abiertas, identidad y memorias. No asumir que todo Raider posee una semilla ni que siempre viaja con Ressa; el material del piloto se incorpora cuando exista el hecho correspondiente. Los nombres de los nuevos NPC no imponen linaje.
- Capítulos: texto escrito + alternativas preescritas; modo clásico completo. La IA opcional puede personalizar expresión y diálogo, no inventar hechos, resultados, costes, opciones ni secretos. El texto se pagina por frases (20–35 palabras como presupuesto orientativo en 410×502); las decisiones tienen su pantalla. No hay temporizador de lectura ni penalización por ausencia real.
- Cualquier ayuda arcana requiere una capacidad existente y una affordance autorizada. Las rutas básicas no exigen don, arma, segundo Guía, red, ni IA. Si falta una precondición, no presentar la acción como posible. Los resultados se resuelven y guardan antes de animar; no alterar puntuaciones por escritura creativa. La progresión cuantitativa se deja a las reglas existentes.
- Las consecuencias se guardan como hechos discretos de instancia; los IDs que siguen son candidatos, no migraciones de esquema. Cada alternativa tiene texto, efecto, recuerdo y eco futuro. Las escenas opcionales no fuerzan a seguir una saga ni se resuelven en ausencia.

## Plan de campaña

| ID | Aventura | Localización (ID del grafo) | Tipo | Estado |
|---|---|---|---|---|
| RB-PILOT | El puente de las mil luces | bruma, puente, vado, linternas | Piloto existente | Conservar |
| RB-A01 | La posada de las cartas que no llegaron | posada | Íntima, misterio | Guion de papel |
| RB-A02 | La bestia bajo las raíces | bosque | Exploración, peligro | Guion de papel |
| RB-A03 | El precio de una promesa | mercado, puente (si accesible), vado, campamento, linternas | Comercio, cooperación | Guion de papel |
| RB-A04 | La canción que nadie enseñó | linternas, atalaya (descubrimiento previo) | Misterio, memoria | Guion de papel |
| RB-A05 | La puerta que aprendió a esperar | cripta | Laberinto, clímax | Guion de papel |

Las aventuras A01–A03 pueden jugarse en distinto orden, si el destino es conocido y accesible. A04 puede ocurrir tras el piloto o tras A01/A02 (cuando se conozca el valle). A05 exige descubrir la cripta y obtener una pista de acceso autorizada en A04 o una investigación alternativa en el Santuario de los Ecos. No exige haber completado las cinco aventuras. Volver al refugio conserva la escena pendiente. A04 y A05 no necesitan que el puente siga abierto.

## Biblioteca de guiones (fuente literaria por aventura)

| ID | Archivo | Desenlaces principales escritos |
|---|---|---|
| RB-PILOT | [El puente de las mil luces](../../PILOT_V010.md) | A/B/C; piloto existente, intacto |
| RB-A01 | [La posada de las cartas que no llegaron](RB-A01-posada-cartas.md) | 2 |
| RB-A02 | [La bestia bajo las raíces](RB-A02-bestia-raices.md) | 3 |
| RB-A03 | [El precio de una promesa](RB-A03-precio-promesa.md) | 3 |
| RB-A04 | [La canción que nadie enseñó](RB-A04-cancion.md) | 2, además de aplazamiento |
| RB-A05 | [La puerta que aprendió a esperar](RB-A05-puerta.md) | 3 |

13 desenlaces principales nuevos; no contar las opciones iniciales, pausas, reanudaciones ni retornos como finales adicionales. Los guiones conservan texto del cuaderno inicial y agregan variantes escritas, tablas de transición y condiciones. No son compilables directamente; la interfaz, nueve voces/arquetipos, integración de reglas y pruebas físicas siguen pendientes.

[Estándar de autoría y ramificación](ESTANDAR_NARRATIVO.md). Este índice recoge el contexto compartido y el banco de aventuras futuras. No duplicar guiones en el índice. Para consultar documentos de reglas y mapa, usar el [README raíz](../../../README.md) y [grafo regional](../../../design/maps/eldrath-graph-v001.json).

## Ecos cruzados y persistencia

| Hecho | Uso posterior permitido |
|---|---|
| letters_consent / letters_guarded | A05 puede evocar la intimidad de los recuerdos; Maela tiene diálogos de retorno distintos. |
| beast_freed / beast_waiting / beast_hazard_marked | Neral reacciona de forma diferente; la arboleda mantiene estado local hasta evento visible. |
| flour_trade_completed / flour_shared / flour_pending | Ressa, mercader y panaderos recuerdan acuerdo y resultado; puente conserva su estado anterior. |
| song_tower / song_valley | Pista del círculo abierto por vías diferentes; no confundir atalaya observada con visitada. |
| crypt_left_safe / crypt_fragment_recovered / crypt_exit_stabilized | Tres recuerdos y recursos distintos; las rutas posteriores se mantienen disponibles según descubrimiento, no según una elección moral supuestamente correcta. |

## Banco de expansión (estado actualizado en Volumen II)

[Volumen II — Allí donde termina el mapa](VOLUMEN_II.md): A06–A13 tienen guiones de papel publicados. El catálogo inicial comprende trece aventuras nuevas más el piloto existente. El banco siguiente registra las premisas de origen.

| ID | Título | Región candidata | Conflicto |
|---|---|---|---|
| RB-A06 | [El invierno de las campanas](RB-A06-invierno-campanas.md) | Cumbres de Aethor | Una comunidad pierde las señales que guían a sus viajeros durante tormentas; rescate y cooperación. |
| RB-A07 | [El jardín de los gigantes](RB-A07-jardin-gigantes.md) | Bosque de Sylvar | Dos aldeas disputan el cuidado de un bosque que crece sobre un Durmiente. |
| RB-A08 | [Los nombres del hierro](RB-A08-nombres-hierro.md) | Tierras de Drakhar | Una familia de artesanos encuentra una inscripción que contradice su tradición. |
| RB-A09 | [La ciudad que amanece dos veces](RB-A09-ciudad-dos-amaneceres.md) | Bastión de Valdren | Una extraña luz altera las costumbres del pueblo y el comercio; investigar sin destruir su vida cotidiana. |
| RB-A10 | [La lluvia sobre la ceniza](RB-A10-lluvia-ceniza.md) | Yermos de Ashkar | Una caravana debe atravesar un territorio que no ofrece refugio fácil. |
| RB-A11 | [El faro bajo las aguas](RB-A11-faro-bajo-aguas.md) | Marismas del Velo | Una luz sumergida atrae viajeros hacia una zona peligrosa; proteger o investigar. |
| RB-A12 | [El reino de las ventanas cerradas](RB-A12-reino-ventanas-cerradas.md) | Reino del Ocaso | Una comunidad protege un secreto de forma comprensible, pero costosa. |
| RB-A13 | [La cosecha de las estrellas](RB-A13-cosecha-estrellas.md) | Valle de Lunareth | Un sistema de canales que sostiene la cosecha empieza a fallar; acuerdos y reparación. |

## Volumen III — El juramento de los que regresan

[Índice, dossier de antagonista y coordinación](VOLUMEN_III.md). Seis guiones con oleadas, jefe por fases, cooperación, misterio, laberinto y vida cotidiana.

| ID | Guion | Familias de desenlace |
|---|---|---|
| RB-A14 | [El estandarte de la ceniza](RB-A14-estandarte-ceniza.md) | 3 |
| RB-A15 | [La fortaleza sin alba](RB-A15-fortaleza-sin-alba.md) | 3 |
| RB-A16 | [La vigilia de las dos hogueras](RB-A16-vigilia-dos-hogueras.md) | 3 |

| RB-A17 | [El nombre que dejó la nieve](RB-A17-nombre-nieve.md) | 3 |
| RB-A18 | [La torre de los nueve ecos](RB-A18-torre-nueve-ecos.md) | 3 |
| RB-A19 | [La noche de las mesas largas](RB-A19-noche-mesas-largas.md) | 3 variantes cotidianas (no familias de desenlace) |

Total hasta Volumen III: 19 guiones nuevos y piloto previo, 52 familias de desenlace de aventuras nuevas y tres variantes cotidianas. [Control de continuidad obligatorio](CONTINUIDAD_NARRATIVA.md). Canon y QA pendientes; no son aventuras ejecutables todavía.

## QA de preproducción

Revisión documental inicial: los cinco guiones usan nodos existentes del grafo, no modifican el piloto, no nombran al Guía en narración, preservan alternativas sin IA, sin don y sin cooperación. Se mantienen riesgos explícitos, desenlaces distintos y recuerdos. Los hechos nuevos no son cambios aprobados de canon. Pendientes antes de integración: revisión literaria humana, voces para nueve arquetipos, paginado y pruebas de lectura en hardware, reglas de encuentros v0.12, compatibilidad de dones, persistencia transaccional, validación de la investigación alternativa del Santuario (ya tiene propuesta escrita A05.PRE; no habilitar aún), descubrimiento de rutas, validación y expansión de escenas de retorno, pruebas de cooperación y accesibilidad. No se afirma que el juego ya ejecute estos capítulos. No reemplazar fuentes previas sin autorización.

## Registro de revisión
- v001: cuaderno creativo presentado al propietario.
- v001a: propietario solicita guardar todas las aventuras detalladas en GitHub; se divide el cuaderno por aventura, conservando texto, añadiendo variantes y mapas de decisiones. A06–A13 siguen siendo conceptos, no guiones completos. Las propuestas técnicas no equivalen a autorización de firmware ni a canon definitivo.

- v002: A06–A09 desarrolladas y enlazadas en Volumen II. Total nueve guiones nuevos y el piloto previo, cuatro conceptos pendientes. Política de entrega: GitHub para guiones/documentación; Drive solo cuando aporte valor o sea necesario para transferencia. Localidades nuevas candidatas, sin cambios en mapa ni firmware.

- v003: A10–A13 publicados; trece guiones nuevos, 37 familias de desenlaces sin contar piloto, nueve macroregiones cubiertas narrativamente. Estándar rector v002 de lectura obligatoria enlazado desde AGENTS.md, NARRATIVE_V010 y README raíz. Guiones no compilados ni probados; nuevas localidades candidatas. Próxima línea editorial propuesta: historias personales, encuentros variados, revisión de repetición estructural y variantes de los nueve arquetipos.

- v004: A14–A16 y Volumen III publicados; Veyran/Orden del Umbral como propuestas de antagonista recurrente, jefe en cuatro pulsos y guion cooperativo con alternativa individual. No se modifica firmware ni reglamento.

- v005: A17–A19 publicados; estándar rector v003 y registro de continuidad, nodos/aristas comprobados en JSON para el lote. A17 reutiliza A06 y profundiza Veyran por testimonios; A18 anexo interior candidato; A19 convivencia, nueve voces de muestra. Sin cambios en mapa, reglas ni firmware.

## Arcos personales — orígenes y crecimiento
[RB-P01: El guardián de la última semilla](arcos/README.md), arco de muestra de Ursak chamánico, tres capítulos publicados con variantes de origen y cierres abiertos. P02 (Lethari guerrera), P03 (Aethrakar erudita), P04 (Ursak guerrero) y P05 (Aethrakar chamánico) publicados en tres capítulos cada uno; P06 (Aethrakar guerrera) y P07 (Ursak erudito) publicados en tres capítulos cada uno; P08 (Lethari erudita) y P09 (Lethari chamánico) completan la primera colección de nueve arcos y veintisiete capítulos personales de papel. El catálogo general se amplía en Volumen IV; capítulos personales se cuentan aparte. [Estándar v006](ESTANDAR_NARRATIVO.md) conserva crecimiento orgánico y segunda revisión literaria, y añade acción épica e interactividad. [Continuidad](CONTINUIDAD_NARRATIVA.md) registra el lote.

P04/P05: [biblioteca de arcos, revisión 003](arcos/README.md). Se conservan los 19 guiones generales más piloto. Validación documental de continuidad registrada; sin implementación.

Revisión literaria: P01–P05 v002, quince capítulos personales; [biblioteca rev005](arcos/README.md). Los 20 guiones generales permanecen sin segunda revisión integral. No se modifica el mapa ni el motor.

P06/P07: [biblioteca rev006](arcos/README.md), seis nuevos capítulos según estándar v005. 7 arcos y 21 capítulos personales; catálogo general intacto. QA documental, no implementación.

P08/P09: [biblioteca rev007](arcos/README.md), seis capítulos nuevos con estándar v005. Cobertura de los nueve arquetipos; 27 capítulos personales, 20 guiones generales incluido piloto, sin implementación ni cambio de mapa. Propuesta siguiente: matriz de convergencia de saga, revisión previa a ejecución.

## Volumen IV — Donde la oscuridad tiene dientes
[Índice de acción, criterios de ritmo y coordinación](VOLUMEN_IV.md).
| ID | Guion | Familias de desenlace |
|---|---|---|
| RB-A20 | [La reina de los hilos negros](RB-A20-reina-hilos-negros.md) | 4 |
| RB-A21 | [La campana sobre los tejados](RB-A21-campana-tejados.md) | 4 |
| RB-A22 | [La cacería del Quebravientos](RB-A22-caceria-quebravientos.md) | 4 |
| RB-A23 | [La galería del último eco](RB-A23-galeria-ultimo-eco.md) | 3 |
| RB-A24 | [El duelo del puente](RB-A24-duelo-puente.md) | 4 |
| RB-A25 | [La noche del último farol](RB-A25-noche-ultimo-farol.md) | 4 |
Total vigente: **25 guiones nuevos + piloto (26), 75 familias generales, tres variantes cotidianas A19, 27 capítulos personales en nueve arcos**. Cinco pulsos máximos por encuentro del Volumen IV; no ejecución. [Matriz de convergencia de saga](SAGA_MEMORIA_CAMINOS_V001.md): evidencia y límites de los nueve arcos y acontecimientos comunes, 19 IDs cotejados con guiones. A25 desarrolla el primer episodio común candidato. Estándar rector v006 sección 13 acción épica. No mapa, arte, reglas ni firmware modificados.

A22/A23 publicados con estándar v006: cacería y escape ambiental, 7 familias nuevas. [Demandas incrementales RB05](RB05_DEMANDAS_NARRATIVAS.md) documenta nuevos NPC/criatura, referencias y requisitos de rig sin modificar su inventario maestro. Geografía candidata de A10/A08 cotejada; ningún cambio al mapa regional ni al motor.

A24/A25 publicados con estándar v006, ocho familias nuevas. A24 conserva piloto y bridge_state; A25 integra la saga sin exigir arcos personales ni victoria. [Demandas RB05/RB07](RB05_DEMANDAS_NARRATIVAS.md). Ocho nodos, siete aristas, tres condiciones de puente y trece IDs de ecos comprobados contra matriz. QA documental, no implementación.
