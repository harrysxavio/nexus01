# RB-A02 · La bestia bajo las raíces
**Lugar:** Arboleda de las Costillas. **Tipo:** exploración, amenaza y protección. **NPC:** Neral, recolector; criatura sin nombre. **Entrada:** arboleda descubierta y ruta abierta. **Salida:** regreso por ruta conocida. No depende del piloto.

### Escena 01 · La madera que no arde

Había árboles tan viejos en la arboleda que los jóvenes crecían sobre sus ramas. Entre los troncos sobresalían costillas de un metal oscuro. Nadie recordaba de qué gigante habían sido, aunque los recolectores sabían que las moras que crecían junto a ellas eran particularmente dulces.

Neral llevaba una cesta vacía y una expresión de profundo agravio.

—Me ha robado el almuerzo.

—¿Quién?

—No lo sé. Tiene la decencia de dejar la cesta.

[R] vio que el suelo, bajo el musgo, se levantaba y bajaba. Neral dejó de hablar. Entre dos raíces apareció una criatura de lomo ancho, cubierta de líquenes. Tenía una de las patas aprisionada bajo un arco de metal. Al percibirlos, abrió las mandíbulas y el bosque se llenó de un sonido semejante a una puerta que chirría.

—Bueno —dijo Neral—. Espero que no le haya gustado el queso.

**Acciones iniciales:** sugerir observar desde cobertura (descubre tensión del arco); sugerir hablar con Neral y retirar la cesta lentamente (descubre que la criatura reacciona al ruido). Ambas llegan a la evaluación del peligro. Cue: suelo pulsa, criatura se agita, hojas caen.

### Escena 02 · El arco

Cada vez que la criatura tiraba de la pata, el arco se hundía un poco más. En su superficie, bajo las hojas, corría una tenue luz azul. La criatura no miraba a [R] sino el espacio detrás de Neral, donde el sendero desaparecía entre los helechos.

—Quiere salir —dijo el recolector.

Se oyó un crujido. Una rama cedió en lo alto y cayó sobre el sendero.

[R] tenía que decidir si acercarse, buscar una manera de descargar el peso o retroceder antes de que todo aquel entramado cediera.

**Decisión:** A liberar el camino de retirada y reducir el ruido (riesgo bajo para los Raiders, criatura sigue atrapada); B coordinar una maniobra con Neral usando una palanca de madera firme hallada en la escena (riesgo de desplome, solo cuando se verifica la posición segura); C protegerse y retirarse hacia el refugio, señalizando el peligro (riesgo de dejar el problema pendiente). Don compatible o técnica existente puede mitigar un coste autorizado, no crear una cuarta solución universal. Si B no es viable, A/C permanecen.

### Escena 03A · Una tregua

[R] retiró las ramas sueltas mientras Neral retrocedía. El bosque, privado de los gritos del recolector, recuperó sus pequeños sonidos: el roce de los insectos, la caída del agua, una hoja que se rompía bajo una bota.

La criatura dejó de forcejear. No estaba libre, pero respiraba con menos violencia. Neral clavó dos ramas en el barro para indicar el límite seguro.

—Traeré ayuda —dijo—. Y un queso distinto. Por si resulta que tiene buen gusto.

**Resultado:** `beast_waiting`; peligro contenido, acceso local condicionado, rescate pendiente. Recuerdo: el silencio de la arboleda. Eco: Neral vuelve a pedir ayuda cuando el Raider regrese, sin avance crítico fuera de pantalla.

### Escena 03B · El peso de la tierra

Neral encontró una rama gruesa. [R] probó primero su apoyo sobre la piedra firme. Cuando levantaron el arco, algo zumbó bajo sus pies. La criatura se debatió, y la rama comenzó a abrirse por la mitad.

—¡Ahora! —gritó Neral.

El peso cedió lo suficiente. La pata se deslizó fuera. Ambos soltaron la rama y retrocedieron cuando el arco volvió a caer. La criatura desapareció entre los helechos, dejando tras de sí un camino de barro y hojas trituradas.

Neral permaneció mirando el lugar por donde se había ido.

—Ni siquiera ha dado las gracias.

A sus pies, sobre el barro, había una mora intacta.

—Retiro lo dicho.

**Resultado:** `beast_freed`; criatura libre, arco inestable y lugar señalizado; no abrir automáticamente una ruta nueva. Recuerdo: la mora. Eco: Neral comparte su conocimiento local, la criatura puede reaparecer solo si se autoriza una escena futura.

### Escena 03C · Las ramas cruzadas

Desde el sendero alto, [R] vio cómo las costillas se perdían entre los árboles. Neral ató dos ramas en forma de cruz para advertir a otros recolectores.

—Mi madre me habría llamado necio por acercarme tanto —dijo.

Guardó la cuerda sobrante y echó a andar.

—No por volver con ayuda.

**Resultado:** `beast_hazard_marked`; retirada segura, rescate pendiente, señal de advertencia. Recuerdo: las ramas cruzadas. Eco: habilitar regreso con apoyo local. No penalizar personalidad cautelosa ni generar una muerte fuera de pantalla.

**Autor (reservado):** no confirmar si la criatura es natural, descendiente de un Forjado o algo distinto. La luz del arco es una observación; no una explicación. El episodio no fija una nueva especie jugable. Cue: idle criatura, sombra, destello, retirada; usar efectos existentes si disponibles.

## Apéndice de implementación narrativa (v001a)

| Escena | Elección / condición | Texto de salida | Siguiente | Hecho |
|---|---|---|---|---|
| A02.S01 | observar cobertura | S01.O | A02.S02 | beast_arc_tension_seen |
| A02.S01 | hablar con Neral | S01.N | A02.S02 | beast_noise_reaction_seen |
| A02.S02 | reducir ruido y despejar retirada | 03A | A02.END | beast_waiting |
| A02.S02 | liberar; posición y herramienta validadas | 03B | A02.END | beast_freed |
| A02.S02 | retirada | 03C | A02.END | beast_hazard_marked |
| A02.END | cerrar capítulo | desenlace elegido | libre | A02_seen |
| A02.R01 | regreso; rescate pendiente | R01.P | A02.R02 | ayuda local disponible si validada |
| A02.R02 | rescatar con condiciones válidas | R02.A | libre | beast_freed_after_return |
| A02.R02 | mantener advertencia | R02.B | libre | pendiente |
| A02.R01 | regreso; bestia libre | R01.F | libre | ninguno obligatorio |

### S01.O — Bajo los helechos
[R] se agachó detrás de una raíz. El arco se movía en sentido contrario a la pata de la criatura; cada tirón parecía hundirlo más.
—Neral, no te acerques todavía.
El recolector obedeció con una rapidez que habría sorprendido a cualquiera que lo conociera.
### S01.N — La cesta
[R] le hizo una seña al recolector. Neral arrastró la cesta despacio; al crujir una rama, la criatura volvió a rugir. Los dos se quedaron quietos hasta que se calmó.
—Le molestan los ruidos —murmuró Neral—. A mí también, cuando estoy almorzando.
### R01.P — Los que vuelven
Neral aguardaba con dos recolectores y una viga corta.
—Esta vez he traído a gente que sabe más que yo. No era difícil encontrarlos.
Desde la senda, comprobaron el arco y la posición de la criatura. Si el rescate es válido, se puede intentar. De lo contrario, mantener perímetro seguro.
### R02.A — El hueco entre las raíces
Con la viga apoyada sobre piedra firme, los recolectores levantaron el arco lo suficiente para que la criatura liberara la pata. Nadie la siguió cuando se perdió entre los árboles.
Neral dejó un puñado de moras junto al sendero.
—Por las molestias.
Registrar el rescate tardío sin reescribir el recuerdo original; no duplicar recompensas.
### R02.B — La señal
Los recolectores comprobaron el suelo y se miraron. No estaba firme.
—Seguiremos vigilando desde aquí —dijo Neral.
El Raider pudo marcharse sabiendo que otros viajeros encontrarían la advertencia antes de alcanzar las raíces. El problema sigue pendiente hasta un evento visible.
### R01.F — El sendero de las moras
Neral había cambiado de camino. Desde la senda alta mostró a [R] un puñado de moras.
—Ahora almuerzo en otro sitio. La experiencia me ha vuelto un hombre prudente. Y sigo teniendo hambre.
No mostrar a la criatura si no existe una escena de reencuentro aprobada.
