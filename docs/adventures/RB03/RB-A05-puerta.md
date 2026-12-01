# RB-A05 · La puerta que aprendió a esperar
**Lugar:** Cripta de los Ancestrales. **Tipo:** exploración, laberinto breve y escape; final del primer ciclo. **Entrada:** cripta descubierta, ruta válida, pista de acceso autorizada (A04 o investigación escrita alternativa en Santuario de los Ecos, pendiente). NPC opcional: Ressa si disponible y acepta; ruta solitaria completa. No presupone origen de la Trama. El Vestigio no es omnisciente.

### Escena 01 · Un lugar para las manos

En la entrada de la cripta no había cerradura. Había una hendidura en la piedra, a la altura de una mano. Sobre ella, casi borrado por el polvo, un círculo abierto.

[R] recordó la figura que había visto o estudiado durante el viaje. El corredor olía a tierra fría. Entre los muros crecían raíces finas que descendían hacia una luz semejante a la del amanecer.

Al rozar el borde de la hendidura, la puerta se abrió apenas un palmo. No lo suficiente para entrar, pero sí para ver una hilera de pequeñas marcas, todas a distinta altura.

Quizá, pensó [R], quien había construido aquello esperaba visitantes muy diferentes.

**Acciones:** sugerir examinar marcas y marco (descubre desgaste, salida manual); sugerir buscar un punto firme para mantener la abertura (descubre acceso lateral practicable). Ambas abren entrada si el motor valida el paso. En caso contrario, retirarse sin perder el descubrimiento. Cue: puerta parcialmente abierta, polvo y raíces.

### Escena 02 · El salón de los nombres

Al otro lado, cientos de placas oscuras cubrían las paredes. Algunas conservaban dibujos: una hoja, un cuenco, una figura con los brazos levantados. Otras estaban lisas.

En el centro del salón había una esfera opaca. Al pasar [R] junto a ella, se encendió una pequeña luz.

—Visitante —dijo algo desde la pared.

No era una voz agradable ni desagradable. Parecía una palabra pronunciada por alguien que llevaba tanto tiempo en silencio que había olvidado cómo terminaban las frases.

—¿Nombre?

[R] podía dar el suyo, preguntar de quién eran aquellas placas o guardar silencio. La voz no respondió a ninguna pregunta sobre el origen del mundo.

**Acciones:** sugerir presentarse voluntariamente (`crypt_name_offered`); sugerir preguntar por las placas (`crypt_records_asked`); observar deja al Raider actuar. Presentarse no crea registro público de datos personales del Guía; solo nombre ficticio. La esfera muestra imágenes borrosas de un lugar cotidiano, no una exposición tecnológica. Si A01 fue completada, el Raider recuerda el sobre cerrado o la mesa; si no, usar reflexión propia sin inventar recuerdos.

### Escena 03 · El corredor que se cierra

La luz cambió de color. Un golpe recorrió el suelo y varias placas cayeron de las paredes. La puerta por la que [R] había entrado comenzó a cerrarse.

—Visitante —repitió la voz—. Salida.

No hubo amenaza. La cripta parecía estar perdiendo la capacidad de mantenerse en pie. En una hornacina baja había una placa suelta que mostraba el mismo círculo abierto. El corredor lateral seguía practicable, pero de su techo caía polvo.

**Decisión:** A sugerir salir de inmediato por el corredor seguro (prioriza integridad); B sugerir recoger únicamente la placa ya suelta y salir por el corredor lateral (solo si es alcanzable sin bloquear salida; coste/riesgo explícito); C sugerir estabilizar la salida con la herramienta o don compatible (solo si el efecto está autorizado, no inventar un efecto). Retirada A siempre disponible si el corredor identificado sigue practicable; si no, el motor ofrece ruta de escape existente. No hay temporizador real. Las tres ramas convergen fuera; no tratar la demora del jugador como derrumbe.

### Escena 04A · Las manos vacías

[R] alcanzó la luz del exterior cuando la puerta volvió a cerrarse. Tras ella se oyó un último golpe y, después, el roce de las hojas sobre la piedra.

No llevaba ningún objeto nuevo. Pero recordaba las marcas de la entrada, la voz y las placas. Dibujó cuanto pudo antes de que los detalles se confundieran con la sombra de la tarde.

**Resultado:** `crypt_left_safe`; sin objeto; cripta restringida hasta revisión futura, recuerdo de las placas; progreso de saga válido. No eliminar conocimiento por no tomar el objeto.

### Escena 04B · El círculo abierto

La placa cabía en una mano. [R] la envolvió en un trozo de tela y siguió el corredor. Detrás, el salón quedó en silencio.

Fuera, la luz del sol reveló pequeñas marcas que no había podido ver en la penumbra. No parecían palabras. En el borde de la placa faltaba una pieza, como si alguna vez hubiera encajado en algo más grande.

**Resultado:** `crypt_fragment_recovered`; objeto de historia candidato (placa suelta), cripta restringida, dibujo y recuerdo. Si inventario o acción no autorizada, B no aparece. No concede poder ni acceso automático.

### Escena 04C · Una salida más

[R] encontró el punto de apoyo que había observado en la entrada. Con la ayuda compatible, mantuvo abierto el paso hasta alcanzar el exterior. La puerta descendió despacio, sin el golpe seco que esperaba.

Desde dentro llegó la misma voz.

—Visitante.

Una pausa.

—Regrese.

**Resultado:** `crypt_exit_stabilized`; salida estabilizada durante la escena, cripta restringida hasta inspección, pista de invitación. No acceso permanente ni reparación completa. Narrar la herramienta o don concreto solo si se usó.

### Epílogo · El desayuno de mañana

Aquella noche, [R] encontró refugio en el primer lugar seguro al que pudo llegar. Alguien había dejado una taza junto al fuego. El humo subía lentamente y, fuera, una criatura nocturna llamaba a su pareja.

[R] pensó en las marcas de la puerta. En quienes habían llegado antes, y en quienes quizá no habían encontrado el camino de vuelta.

Luego pensó en el desayuno.

El mundo era demasiado grande para comprenderlo en una sola noche. Y todavía quedaban muchos caminos.

**Estado común:** `first_cycle_crypt_seen`; el capítulo termina con acceso al diario y objetivo libre, sin forzar final de campaña. El refugio no se concreta hasta conocer una ruta válida. Ninguna rama revela qué eran los Ancestrales ni por qué desaparecieron. El epílogo no exige haber realizado A01/A02/A03.

**Autor (reservado):** la esfera puede ser un Vestigio con una función limitada de acogida o memoria. No confirmar tecnología ni origen, no introducir orbe todopoderoso, no revelar Guías. La invitación de 04C abre una posibilidad futura, no obliga a un regreso. Cue: luces, polvo, cierre de puerta, respiración, salida; efectos reutilizables y sin dependencias de audio.

## Apéndice de implementación narrativa (v001a)

| Escena | Elección / condición | Texto de salida | Siguiente | Hecho |
|---|---|---|---|---|
| A05.S01 | examinar marco | S01.M | A05.S02 si paso validado | crypt_manual_exit_seen |
| A05.S01 | buscar apoyo | S01.A | A05.S02 si paso validado | crypt_side_access_seen |
| A05.S01 | acceso inválido / retirada | S01.P | libre | crypt_entry_pending |
| A05.S02 | dar nombre ficticio | S02.N | A05.S03 | crypt_name_offered |
| A05.S02 | preguntar por placas | S02.R | A05.S03 | crypt_records_asked |
| A05.S02 | guardar silencio | S02.O | A05.S03 | ninguno |
| A05.S03 | escape seguro | 04A | A05.END | crypt_left_safe |
| A05.S03 | placa suelta; acceso e inventario válidos | 04B | A05.END | crypt_fragment_recovered |
| A05.S03 | estabilizar; efecto y objetivo autorizados | 04C | A05.END | crypt_exit_stabilized |
| A05.END | alcanzar refugio válido | epílogo | libre | first_cycle_crypt_seen |

### S01.M — La marca de las manos
[R] recorrió el marco con la mirada. En el borde inferior había arañazos recientes y una pieza que podía moverse desde dentro. La puerta no parecía hecha para encerrar a nadie.
### S01.A — El borde de piedra
Al apartar unas ramas, [R] descubrió un hueco lateral. El suelo estaba firme hasta el umbral. Más allá habría que comprobarlo de nuevo.
### S01.P — El umbral
[R] retiró la mano. Una puerta que apenas se abría no era una invitación suficiente.
Conservó el dibujo del círculo y regresó por donde había venido, si esa ruta seguía siendo válida.
### S02.N — Un nombre
[R] pronunció su nombre. La luz se detuvo durante un instante.
—Visitante —repitió la pared.
En una placa vacía apareció un dibujo que se desvaneció antes de que pudiera distinguirlo. No confirmar que existe un registro persistente.
### S02.R — Los que estuvieron aquí
—¿De quién son estas marcas?
La pared tardó en responder.
—Visitantes.
[R] miró las placas. Algunas estaban casi a ras del suelo. Otras, a una altura que no habría alcanzado sin una escalera.
### S02.O — El silencio
[R] no respondió. La esfera mantuvo su luz, sin insistir. En la pared apareció la imagen borrosa de un cuenco y algo parecido a una ventana abierta.
### A05.PRE — Investigación alternativa del Santuario de los Ecos (propuesta escrita, no habilitar hasta validar)
Una encargada del Santuario extendió un pliego de papel sobre la mesa. En él había un círculo abierto y el dibujo de una colina. 
—Se copiaron de un fragmento que trajeron hace mucho. Nadie supo decirme para qué servía.
[R] podía pedir permiso para copiar el símbolo o preguntar por el camino. Con permiso, copiarlo; la encargada señala únicamente una ruta que pueda ser verificada por el grafo. Si no hay consentimiento o acceso válido, conservar el rumor y permitir regresar. La escena otorga la pista candidata open_circle_clue, no un descubrimiento automático de la cripta. No obliga a realizar A04. Esta extensión resuelve el hueco de guion, no aprueba por sí sola el desbloqueo técnico.
### A05.END — condición de cierre
Después de la salida, solo mostrar el epílogo en un refugio alcanzable. Si no hay ruta segura, ofrecer pausa/consulta de rutas sin escribir una llegada falsa. Si se pospone, conservar resultado de la cripta y epílogo pendiente. La rama C requiere evidencia de apoyo observado (S01.M o S01.A si aplicable; inspección adicional autorizada) y efecto compatible.
