# RB-A01 · La posada de las cartas que no llegaron
**Lugar:** Posada del Farol Torcido. **Tipo:** misterio íntimo. **Motivo:** la diferencia entre recordar y poseer un recuerdo. **NPC:** Maela, posadera; Ivar, viajero. Ambos son candidatos. Maela protege la intimidad de los huéspedes; Ivar busca una despedida que nunca tuvo. **Entrada:** la posada es accesible. **Salida:** descanso o viaje libre. Sin combate obligatorio.

### Escena 01 · Un huésped de más

La posada tenía siete ventanas, seis mesas y una puerta que se negaba a cerrar cuando llovía del norte. Maela decía que era por cortesía con el viento. El carpintero del pueblo sostenía una opinión menos poética.

[R] había terminado la sopa cuando la posadera dejó sobre la mesa un cuenco de leche caliente.

—Para el de la silla vacía —dijo.

—¿Espera a alguien?

—Todos esperamos a alguien. La diferencia es que aquí cobramos por adelantado.

Sonrió, recogió los platos y fue a buscar leña. En la silla vacía había una carta. El papel estaba seco, aunque la mesa tenía un cerco de agua. En el sello, [R] reconoció la marca de la posada, pero las letras del destinatario eran tan antiguas que apenas se distinguían.

Cuando volvió Maela, traía la leña y había perdido la sonrisa.

—Otra vez —dijo.

**Acción:** sugerir preguntar en privado o examinar el sello sin abrir la carta. La primera vía obtiene el testimonio de Maela; la segunda observa que el sello repite una figura del dintel. Ambas llevan a la escena 02. Observar deja actuar al Raider según personalidad. Cue: lluvia, vapor, silla vacía; expresión de sorpresa contenida.

### Escena 02 · El cajón

Maela abrió un cajón de la recepción. Dentro había cartas atadas con cintas de todos los colores. Algunas estaban fechadas en inviernos que [R] no había vivido.

—Mi madre guardaba las que nadie venía a buscar. Cuando cerramos el viejo camino, dejaron de llegar viajeros. Pero las cartas no dejaron de aparecer.

Un golpe en la puerta interrumpió la conversación. Ivar entró con el abrigo empapado y una bolsa de herramientas al hombro. Vio el papel de la mesa y se quedó inmóvil.

—Esa letra —dijo—. Mi hermana hacía la última raya demasiado larga. Decía que así las palabras no se quedaban solas.

Maela puso una mano sobre la carta.

—No lleva tu nombre.

Ivar tardó en contestar.

—Lo sé.

La madera del dintel emitió tres golpes suaves. [R] vio entre las vetas una línea de metal tan fina como un cabello. Maela no la había visto nunca, o fingía no verla.

**Decisión principal:** A ofrecer mediar para averiguar quién puede recibirla; B sugerir custodiarla cerrada y averiguar de dónde procede. Riesgo visible: la primera exige la voluntad de ambos; la segunda deja a Ivar sin respuesta inmediata. No hay opción de leer o entregar correspondencia ajena por la fuerza. Un don de pista compatible puede revelar solo la coincidencia del sello y el dintel, no el contenido ni el destinatario.

### Escena 03A · El nombre en el reverso

Ivar se quitó los guantes. Maela giró la carta sin romper el sello. En el reverso, bajo una mancha de cera, había dos palabras: «Para Maela».

—Vaya —dijo Ivar.

La posadera pasó el dedo por las letras. Después de un silencio, le preguntó si quería quedarse mientras la abría. Él asintió. [R] se apartó hacia el hogar.

Más tarde, Ivar dejó unas monedas junto al cuenco de la silla vacía.

—Mi hermana decía que esta era la peor sopa de la región.

—La tuya se está enfriando —contestó Maela.

—Precisamente por eso he vuelto.

**Resultado:** `letters_consent`; Maela decide compartir parte de su recuerdo con Ivar, fuera de la vista del Raider. Ambos aceptan conversar. Recuerdo: una mesa para dos. Eco: Maela o Ivar ofrecerán testimonio voluntario si se vuelve a la posada. No revelar el contenido de la carta.

### Escena 03B · El sobre cerrado

Maela guardó la carta en una caja nueva y escribió la fecha en el borde del papel. Ivar observó sus manos hasta que cerró la tapa.

—¿Y si nunca sé qué decía?

—Entonces —dijo Maela— tendrás derecho a volver a preguntar.

Ivar miró la lluvia. Parecía dispuesto a marcharse, pero se quitó el abrigo y pidió una habitación. En el dintel, la línea de metal perdió su brillo.

Antes de dormir, [R] encontró una hoja en blanco debajo del plato. No había sello, ni nombre, ni fecha. La dejó donde estaba.

**Resultado:** `letters_guarded`; carta custodiada por Maela, pregunta pendiente sin penalización por tiempo real. Recuerdo: el sobre cerrado. Eco: al regresar, Maela puede autorizar examinar el dintel, Ivar conserva su incertidumbre. No convertir el misterio en fracaso.

**Cierre común:** A la mañana siguiente, la puerta seguía sin cerrar. Maela le había puesto un cartel: «Se admiten viajeros. Se ruega al viento que pague su parte».

**Autor (reservado):** el dintel puede estar vinculado con un Vestigio de transmisión o memoria. No fijar origen ni autenticidad de las cartas. Pistas visibles, no certeza. Animación: lluvia, vela y línea de luz breve; sin nuevos sprites obligatorios.

## Apéndice de implementación narrativa (v001a)
Las siguientes ampliaciones conservan el guion precedente. IDs de escena estables, no IDs de ramas Git. El resultado se guarda antes de mostrar la transición. Las sugerencias son del Guía; el Raider conserva autonomía.

| Escena | Elección / condición | Texto de salida | Siguiente | Hecho |
|---|---|---|---|---|
| A01.S01 | preguntar en privado | S01.P | A01.S02 | letters_maela_testimony |
| A01.S01 | examinar sello sin abrir | S01.E | A01.S02 | letters_lintel_seen |
| A01.S01 | observar | S01.O | A01.S02 | ninguno, hasta conversación |
| A01.S02 | mediar; ambos aceptan | 03A | A01.END | letters_consent |
| A01.S02 | custodiar / consentimiento no obtenido | 03B | A01.END | letters_guarded |
| A01.END | cierre común | cierre del guion | libre | A01_seen |
| A01.R01 | regreso con letters_consent | R01.A | libre | testimony_shared si autorizado |
| A01.R01 | regreso con letters_guarded | R01.B | libre | lintel_permission si autorizado |

### S01.P — Preguntar
[R] esperó a que Maela terminara de recoger las mesas. Cuando la última silla estuvo sobre su mesa, le señaló la carta.
—¿No es la primera, verdad?
Maela miró el fuego.
—La primera llegó cuando mi madre todavía vivía. Ven. Será mejor que te enseñe algo.
### S01.E — Examinar
[R] acercó la lámpara sin tocar el sello. La figura parecía una puerta con tres pequeñas rayas. Levantó la mirada hacia el dintel. Allí estaba el mismo dibujo, casi oculto bajo la madera.
—¿Quién hizo esa marca?
—Si lo supiera, dormiría mejor —contestó Maela.
### S01.O — Observar
[R] permaneció junto al fuego. Maela recogió la carta sin abrirla; después de un momento, volvió a dejarla.
—¿Sabes guardar un secreto, viajero?
La posadera abrió el cajón.
### R01.A — La mesa reservada
Maela había cambiado el mantel de la mesa. Ahora tenía dos tazas.
—No resolvimos gran cosa —dijo—. Pero Ivar ha vuelto tres veces. Antes venía una vez al año.
Si ambos desean compartir, cuentan únicamente que la marca del dintel antecede a la posada. No exponer carta privada ni afirmar origen. Si no, terminar con la conversación cotidiana.
### R01.B — El cajón sigue cerrado
—Todavía la guardo —dijo Maela, dejando la llave en el bolsillo.
Luego señaló la madera sobre la puerta.
—Eso, en cambio, no pertenece a nadie. Puedes mirar, siempre que no arranques nada.
Si el Raider inspecciona con autorización, registrar permiso y observación; no abrir la carta. Si prefiere descansar, cerrar sin cambio.
