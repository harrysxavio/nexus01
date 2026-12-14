---
name: rune-boy-studio-playtest
description: Ejecutar producción y QA Sprite-First de retratos, secuencias, magia y escenas narrativas Watch en Rune-Boy. Usar en AVANZA para cambios de arte, ritmo, presentación o interacción.
---

# Una prueba con arte real

Desde la raíz del repositorio, usar Python del entorno NEXUS, Pillow y Playwright existentes. NEXUS indica el workspace privado que contiene drive-mirror y out. CHROMIUM apunta al ejecutable ya verificado. STUDIO es la URL privada HTTPS con /studio/ final. No introducir credenciales. Si el cliente solo tiene GitHub, usar el ejemplo y entregar el manifiesto al titular del entorno. Registrar NOT_VERIFIED hasta recibir evidencia de ejecución.

```bash
P=.agents/skills/rune-boy-studio-playtest/scripts
"$NEXUS/.venv/bin/python" "$P/material.py" "$NEXUS"
"$NEXUS/.venv/bin/python" "$P/watch.py" "$NEXUS" "$NEXUS/out/watch-qa" --studio "$STUDIO"
```

`watch.py` toma primero el ejecutable que informa `playwright.chromium.executable_path`. En Ubuntu headless también reconoce el `chromium_headless_shell` del caché del usuario cuando Playwright instaló solo ese paquete. No requiere localizar `chrome` en `PATH` ni definir `CHROMIUM`. Una ruta excepcional puede pasarse con `--chromium /ruta/al/chrome`. Antes de lanzar valida que el archivo exista y falla con un mensaje accionable. El paquete Python Playwright y el navegador deben ser de la misma instalación del entorno del proyecto; no resolver una ausencia buscando ejecutables arbitrarios del sistema.

El primer comando coteja bytes y geometría. El segundo lee la interfaz real, intercepta solicitudes de escritura y ejecuta las acciones en SQLite temporal mediante RM09 local. Usar el mismo commit de juego que el desplegado. Guardar las capturas en una carpeta privada nueva. Un error, un interlocutor ausente o una página recortada interrumpe la prueba. Nunca usar Python con optimización de aserciones. No escribir decisiones desde la prueba.

## Recetas por disciplina

1. RB05 y RB01. Recuperar la decisión de maestro, acotar el gesto con el cue de RB03 y marcar los rasgos protegidos. Abrir el neutral y el derivado a escala idéntica. Para Maela cordial v001, expression verifica el SHA del neutral y mide el rectángulo de cambio. Se observó [424,253,625,456] sin cambio de alfa. Es un ejemplo medido, nunca una máscara para otra cara. Comparar la lectura en diálogo y en silencio. Si el gesto parece superpuesto o es ilegible, rehacer desde neutral por el custodio, sin encadenar derivados.
2. RB08 y RB07. Descomponer el gesto en reposo, intención, acento y retorno. Probar primero la clave completa en escenario con ancla fija. motion exige celdas distintas y retorno al inicio en esquiva y defensa. Ver a velocidad normal y luego cuadro a cuadro. Comparar esquiva 720 ms y defensa 900 ms con ancla [104,274]. Corregir el tiempo del acento antes de pedir más poses. Un apoyo que patina exige revisión corporal.
3. RB04 y RB06. barrier verifica frente y fondo para 18 cuadros, 1790 ms, una vuelta. Reproducir defensa ordinaria y G01 con estados equivalentes. Comprobar visualmente borde frontal, rostro y lectura del HUD en G01.png y el resultado persistido en recapG01.png. Si la reserva cambia sin recibo o el clic repite el coste, bloquear integración. Validar reglas con python -m unittest tests.nexus_studio.test_mvp01_policy_vectors.
4. RB03 y RB07. Mantener voz, orden, información privada y condiciones. Cortar por oración próxima al límite o palabra completa, sin perder texto. Comparar ask_private y observe, abrir los dos recuerdos y volver a jugar. watch exige menos de 41 y 34 pasos respectivamente. Inspeccionar la cara, pista, escenario y botones en maela.png e ivar.png. Corregir ajuste de líneas antes de reducir tipografía. La simulación no certifica la escala física.
5. RB02 y RB11. En la Posada comprobar que fuego y lluvia se recortan con las máscaras autorizadas. En hold.png, comprobar reposo durante amenaza sin alterar el turno. En el resumen comparar elección del Guía y respuesta real. Mantener separados clips técnicos, integración y autorización.

Para aplicar a una entrega nueva, cambiar la selección del caso en una prueba dedicada con su registro real, mantener los casos base y ejecutar ambos. Adjuntar revisión anterior, SHA exacto, evidencia y defecto observado. La prueba no firma arte.

Adaptación propia de procedimientos de Game Studio 0.1.2 MIT fijados en el [registro](../nexus-avanza/references/registro.md), con fuentes y decisiones locales. Sin código externo copiado.

## Autocorrección antes de solicitar aprobación

En Animation Lab elegir Caminar, pausar y activar **Superponer cuadro anterior**. Comparar dos apoyos sucesivos y avanzar de uno en uno. El contorno turquesa es una ayuda de inspección temporal. No exportarlo ni tratarlo como una capa artística. Si hay deslizamiento, volver al ancla de suelo de esa pose y contrastar el desplazamiento con el contrato de escena. Si el contorno del torso cambia de volumen, comprobar la silueta y pedir una nueva clave al custodio antes de crear intermedios. Desactivar la ayuda y reproducir a 1× en escenario.

Para gestos de conversación, ocultar el rótulo de emoción y pedir a un revisor independiente que describa el gesto. Comparar su lectura con el cue, primero en silencio y después dentro del diálogo. Si falla, verificar juntos cejas, párpados, orientación de la cabeza, hocico y tensión del cuello. Definir qué regiones pueden cambiar para el siguiente intento. No pegar una boca ni fijar todos los contornos de una expresión. Registrar el fallo específico y la corrección. Si no hay revisor, mantener la evaluación perceptual pendiente.

Para combate, pausar al final de la anticipación y comprobar si la silueta permite distinguir intención y dirección. Verificar recuperación y retorno visual a reposo sin retroceder la simulación. Un movimiento indistinguible de otro exige cambiar la clave, no añadir más intermedios. Para VFX leer primero la pose sin efecto, luego a velocidad real con capas activas y por último con movimiento reducido. Mantener legibles ojos y decisiones.

Adaptación independiente del flujo de claves y superposición de [Krita 5.3](https://docs.krita.org/en/user_manual/animation.html). No requiere instalar Krita.
