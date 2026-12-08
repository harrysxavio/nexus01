# RUNE-BOY — Crónicas de los Raiders (subtítulo provisional)

Dos o más Guías Arcanos acompañan a protagonistas autónomos llamados Raiders en Eldrath, un mundo de fantasía original. Hardware objetivo: Waveshare ESP32-S3-Touch-AMOLED-2.06 (410 × 502 px).

## Estado: v0.12 — preproducción, revisión humana
No implementar firmware, backend ni integración IA hasta aprobación explícita. Las decisiones expresadas por el dueño están recogidas en [brief maestro](docs/VISION_V03.md); las propuestas no aprobadas están identificadas. [Índice de entregables](docs/INDEX_V03.md).

- [Jugabilidad](docs/GAMEPLAY.md) · [Raiders](docs/RAIDERS.md) · [Narrativa](docs/NARRATIVE.md) · [Círculo](docs/CIRCLE.md)
- [Hardware, Wi-Fi, Bluetooth y hosting](docs/HARDWARE_CONNECTIVITY.md) · [Motor de personalidad](docs/PERSONALITY_ENGINE.md)
- [Arte y animación](docs/ART_ANIMATION.md) · [UX vigente](docs/UX.md) · [Arquitectura](docs/ARCHITECTURE.md) · [Roadmap](docs/ROADMAP.md)
- [Demostración animada v0.3](design/v03/scene-demo.html): abrir localmente en un navegador tras clonar. Usa personajes históricos (lobo/ciervo/cuervo), simula escenas y decisiones; no es juego, IA ni firmware.
- [Emblema de referencia](design/v03/emblem.svg) · [Siluetas históricas](design/v03/raiders.svg) · [Catálogo vigente v0.6](docs/RAIDERS.md) · [Nueve historias](docs/CHARACTERS_V06.md) · [Animación por raza](docs/ANIMATION_REUSE_V06.md) · [Arte y castas](docs/CASTE_ART_V05.md) · [Escena y marco](design/v03/scene.svg)
- [Pruebas de aceptación](docs/ACCEPTANCE.md) · [Registro de decisiones](docs/DECISIONS.md).

La documentación v0.2, los SVG v0.2 y prototype/index.html son históricos. No usar sus supuestos de dos jugadores, combate directo ni clases antiguas como requisitos actuales. Repositorio público: nunca almacenar secretos, grabaciones o información privada.

## Próximo paso
- [Ruta de decisiones y entregables](docs/NEXT_STEPS.md)
- [Plan candidato de hosting Hostinger](docs/HOSTING_PLAN.md) (sin contratación ni despliegue)

## Identidad v0.7 (vigente)
[Nueve arquetipos, identidad variable y tres preguntas](docs/IDENTITY_V07.md) · [Forja IA del don](docs/DON_FORGE_V07.md) · [MicroSD y variantes](docs/STORAGE_VARIANTS_V07.md). Las referencias v0.6 a individuos fijos y don aleatorio quedan reemplazadas. Forja híbrida C aprobada; pesos pendientes.

## Mitología y magia v0.8
[Origen de Eldrath y Guías](docs/MYTHOLOGY_V08.md) · [Reglas de magia](docs/MAGIC_V08.md). Propuestas para aprobación humana. Preguntas sobre el Guía y variantes visuales aprobadas; formulación y pruebas pendientes.

## Atlas y piloto v0.9
[Atlas](docs/ATLAS_V09.md) · [Mapa de autor](design/v09/atlas.svg) · [Dirección narrativa](docs/NARRATIVE_STYLE_V09.md) · [Piloto El puente de las mil luces](docs/PILOT_V09.md). Propuestas para revisión; no firmware.

## Narrativa v0.10
[Dirección literaria y libertad](docs/NARRATIVE_V010.md) · [Voces y rúbrica](docs/VOICE_V010.md) · [Piloto revisado](docs/PILOT_V010.md). Revisión humana pendiente; sin implementación.

## Reglamento v0.11
[Personalidad y agencia](docs/RULES_V011.md) · [Progresión, armas y objetos](docs/PROGRESSION_V011.md) · [Vectores de referencia](design/v011/rules.json). Baseline candidato, sin implementación.

## Dos voluntades v0.12
[Autonomía](docs/DUAL_AGENCY_V012.md) · [Encuentros](docs/ENCOUNTERS_V012.md) · [Códice Guía](docs/GUIDE_CODEX_V012.md) · [Compañía y herramientas](docs/COMPANION_V012.md). Diseño candidato, no firmware.

## Producción artística v0.13
[Biblia visual](docs/ART_BIBLE_V013.md) · [Ancla de Tovan](design/v013/tovan_anchor.png) · [Metadatos de animación](design/v013/animations.json). Piloto gráfico; ZIP completo entregado en chat.

## Revisión gráfica por disciplinas
[Centro de diseño](design/README.md) · [Catálogo de producción](design/ASSET_CATALOG.md). GitHub es fuente oficial. El paquete binario v0.13 está parcialmente publicado; ver manifiesto exacto y transferencia pendiente. Las versiones históricas se conservan.

## Biblioteca narrativa RB03 — Las cosas que permanecen
[Índice de aventuras](docs/adventures/RB03/README.md) · [Estándar rector de autoría narrativa (lectura obligatoria)](docs/adventures/RB03/ESTANDAR_NARRATIVO.md). Cinco guiones literarios completos de papel con 13 desenlaces principales, variantes y consecuencias persistentes; registro aprobado por el propietario. [Volumen II](docs/adventures/RB03/VOLUMEN_II.md): ocho guiones adicionales; catálogo inicial de trece aventuras nuevas y 37 familias de desenlaces, más el piloto. Nueve macroregiones cubiertas en papel. Piloto v0.10 intacto. Sin integración de firmware; QA, voces y canon de detalles pendientes.

## Volumen III — El juramento de los que regresan
[Índice y dossier de antagonista](docs/adventures/RB03/VOLUMEN_III.md). A14–A19 escritos: 19 guiones nuevos más el piloto, 52 familias de desenlace sin contar piloto y tres variantes cotidianas. [Control de continuidad](docs/adventures/RB03/CONTINUIDAD_NARRATIVA.md) obligatorio. Antagonista y localidades candidatos, jefe por fases y cooperación opcional. Sin implementación ni QA física.

## Arcos personales RB03 — origen y crecimiento
[Biblioteca de arcos](docs/adventures/RB03/arcos/README.md). RB-P01, El guardián de la última semilla: tres capítulos de papel del Ursak chamánico, variantes de origen y cierre abierto. Estándar narrativo v005: crecimiento emocional orgánico y segunda pasada literaria obligatoria. Cinco arcos existentes revisados a v002. P02 Neris, P03 Saeryn, P04 Rhydan, P05 Maelor, P06 Kaedra, P07 Orven, P08 Elira y P09 Siven escritos: nueve arcos de muestra, veintisiete capítulos personales, nueve arquetipos cubiertos; sin implementación, sin modificar catálogo general ni mapa.

### RB03 — Acción épica y convergencia
[Volumen IV](docs/adventures/RB03/VOLUMEN_IV.md) incorpora A20 (araña gigante) y A21 (defensa urbana), 22 aventuras generales incluido piloto, 60 familias de desenlace y 27 capítulos personales. [Estándar v006](docs/adventures/RB03/ESTANDAR_NARRATIVO.md) añade acción épica sin cambiar reglas. [Matriz de saga](docs/adventures/RB03/SAGA_MEMORIA_CAMINOS_V001.md) conecta evidencias opcionales; 19 IDs cotejados. Guiones de papel, QA de mapa interior, ejecución, arte y placa pendientes.

RB03 actualización Volumen IV rev002: A22 Quebravientos y A23 Galería del último eco, 24 aventuras generales incluido piloto, 67 familias de desenlace y 27 capítulos personales. [Demandas narrativas incrementales RB05](docs/adventures/RB03/RB05_DEMANDAS_NARRATIVAS.md). Estándar v006; anclas y rutas regionales candidatas, no implementación.

RB03 actualización Volumen IV rev003: A24 El duelo del puente y A25 La noche del último farol. 26 aventuras generales incluido piloto, 75 familias y 27 capítulos personales. A25 primer episodio común candidato de saga, sin dependencia de arcos. [Índice](docs/adventures/RB03/VOLUMEN_IV.md) y [demandas RB05/RB07](docs/adventures/RB03/RB05_DEMANDAS_NARRATIVAS.md). QA documental, no implementación.
