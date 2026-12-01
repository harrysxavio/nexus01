# RB-A04 · La canción que nadie enseñó
**Lugar:** Valle de las Mil Linternas; Atalaya del Susurro solo al descubrir su ruta. **Tipo:** misterio, asombro, vínculo. **NPC:** Lume, cuidadora de faroles; coro de vecinos. **Entrada:** valle descubierto; piloto resuelto o A01/A02 completada. Si el Raider conoce a Basto o la niña del piloto, usar un saludo contextual sin imponer su presencia. Si posee la semilla del piloto, no revelar todavía la palabra reservada.

### Escena 01 · La cuarta nota

Al caer la tarde, las linternas del valle se encendían una tras otra. Lume caminaba entre ellas con una pértiga larga y un silbido breve. Tres notas. Siempre tres.

Aquella noche alguien añadió una cuarta.

Lume dejó la pértiga en el suelo.

—Mi abuela cantaba así.

La melodía llegó de nuevo desde la colina, tan tenue que por un momento [R] creyó que era el viento. Los vecinos salieron de las casas. Un pequeño comenzó a repetirla sin saber por qué; su padre le puso una mano en el hombro.

—¿Quién vive allá arriba? —preguntó [R].

—Nadie —respondió Lume—. Hace mucho que nadie vive allí.

**Acción:** sugerir preguntar por la melodía (Lume recuerda que su abuela la usaba para contar faroles); sugerir observar el patrón de luces (cuatro destellos coinciden con la nota). Ambos dan información distinta; pueden reunirse en una conversación. La colina es una pista de la Atalaya, no la revela automáticamente como visitada.

### Escena 02 · Lo que el viento lleva

Lume extendió sobre una mesa un paño bordado. Mostraba la colina y una aguja delgada que sobresalía entre los árboles. Había un camino marcado por pequeños círculos.

—Mi abuela me prohibía subir sola. Jamás me dijo por qué.

Afuera, las linternas se apagaron durante un latido. La melodía volvió, esta vez incompleta.

**Decisión:** A sugerir una expedición con Lume cuando la ruta a la atalaya haya sido descubierta y comprobada; B sugerir reproducir la melodía desde el valle junto con los vecinos, con su consentimiento. Puede observar o aplazar. Si no se puede viajar, B permite progresar. No usar la semilla como llave universal ni atribuirle un efecto no autorizado.

### Escena 03A · La aguja

La atalaya no tenía escaleras en su interior. De su corona descendían hilos de metal, ocultos entre las enredaderas. Lume tocó uno con la punta de su pértiga y retrocedió cuando la melodía resonó de nuevo.

—Es la canción —dijo.

En la base de la aguja, [R] encontró una figura grabada: un círculo abierto por una de sus orillas. Lume copió el dibujo en el reverso del paño. No tocaron el resto.

Cuando bajaron la colina, las luces del valle seguían encendidas. Por primera vez, Lume no silbó para contarlas. Escuchaba.

**Resultado:** `song_tower`; atalaya explorada, figura copiada y rumor de acceso a la cripta autorizado por interpretación posterior. Recuerdo: la cuarta nota en la colina. No afirmar que el metal es una antena.

### Escena 03B · La respuesta

Lume cantó las tres notas junto al primer farol. Los vecinos se sumaron, algunos demasiado pronto y otros demasiado tarde. Al llegar a la cuarta, todos callaron.

Desde la colina llegó una nota distinta. Una sola.

Durante un instante, los faroles formaron una figura que [R] pudo dibujar: un círculo abierto. Lume se rio; después se cubrió la boca con la mano.

—Ojalá hubiera estado mi abuela.

Nadie encontró una respuesta que no estropeara el momento. Siguieron cantando.

**Resultado:** `song_valley`; figura observada, testimonio colectivo, atalaya no explorada. Recuerdo: el coro del valle. La pista permite investigar la cripta por vías autorizadas; no desbloquea automáticamente un nodo secreto.

**Cierre:** Al amanecer, Lume volvió a encender los faroles. Tres notas, una pausa y una cuarta, esta vez suya.

**Autor (reservado):** la coincidencia sonora puede tener relación con un Susurro antiguo o con la Trama; no resolver origen. La figura es un motivo propuesto, no sustitución de la palabra perdida del piloto. Cue: luz secuencial, vibración ambiental opcional, melodía original de cuatro notas aún por diseñar. El sonido no es requisito de juego: mostrar destellos y texto.

## Apéndice de implementación narrativa (v001a)

| Escena | Elección / condición | Texto de salida | Siguiente | Hecho |
|---|---|---|---|---|
| A04.S01 | preguntar a Lume | S01.L | A04.S02 | song_family_testimony |
| A04.S01 | mirar faroles | S01.F | A04.S02 | song_pattern_seen |
| A04.S02 | expedición; ruta descubierta, abierta y consentimiento | T.A | A04.S03A | atalaya_visit_pending |
| A04.S02 | cantar con vecinos que aceptan | 03B | A04.END | song_valley |
| A04.S02 | aplazar | S02.P | libre | song_pending |
| A04.T | viaje validado y llegada | 03A | A04.END | song_tower |
| A04.T | ruta no válida | S02.P | libre/refugio | song_pending |
| A04.END | cierre común | cierre del guion | libre | open_circle_clue |
| A04.R01 | retorno pendiente | R01.P | A04.S02 | conservar descubrimientos |

### S01.L — Tres notas
Lume se apoyó en la pértiga.
—Mi abuela nunca sabía cuántos faroles llevaba encendidos. Cantaba para contarlos. Cuando se equivocaba, inventaba otra estrofa.
### S01.F — Cuatro luces
[R] observó las casas. Tres faroles parpadearon, uno detrás de otro. Al llegar la cuarta nota, una luz distante respondió.
Lume miró en la misma dirección.
—Eso no lo había visto nunca.
### T.A — La cuesta
El viento olía a hojas mojadas. Lume avanzaba con la pértiga sobre el hombro, deteniéndose donde el camino se volvía estrecho.
—Mi abuela habría dicho que no tengo remedio.
Consultar descubrimiento y ruta linternas-atalaya; narrar llegada solo si se completa el recorrido.
### S02.P — La canción de mañana
Lume dobló el paño y lo guardó.
—La canción ha esperado tantos años. Puede esperar una noche más.
El Raider conserva lo aprendido. No forzar expedición, no simular que la canción se pierde por ausencia real.
### R01.P — El paño
Lume tenía el paño abierto sobre la mesa. Había añadido una cuarta marca junto a las otras tres.
—He estado pensando —dijo—. Quizá debamos escuchar antes de subir.
Ofrecer las acciones elegibles de S02, sin duplicar hechos ni inventar una visita.
