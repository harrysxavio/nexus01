# Especificación UX v0.1

Pantalla 410×502 px, diagonal 2,06 pulgadas. Área teórica aproximada 33×40,5 mm; verificar área útil y esquinas al recibir hardware. Un objetivo de 7–9 mm equivale aproximadamente a 87–112 px. Estos tamaños son hipótesis de diseño, no pruebas de usabilidad.

## Sistema visual
- Negro #050806; verde #A3EF79; bosque #18281B; runas #507D46; oro #C4A46B.
- Tipografía monoespaciada clara para interfaz; pixel art original para escenas. Evitar scanlines intensas sobre texto.
- Margen de 16–20 px; separación 12 px; objetivos principales de al menos 88×88 px.
- Texto habitual 24–28 px; títulos 30–36 px; reloj 72–84 px. Validar contraste y legibilidad en el dispositivo.
- No más de tres acciones importantes por vista; iconos con etiqueta.

## Navegación
Carrusel raíz: Hermandad ← Inicio → Aventura → Herramientas.
Swipe izquierda avanza; swipe derecha retrocede. Flechas táctiles equivalentes.
Swipe arriba en raíz abre panel contextual (personaje); swipe abajo vuelve a inicio. En listas y narrativas el gesto vertical se reserva al desplazamiento; evitar conflictos. Los diálogos y grabaciones bloquean gestos destructivos. No iniciar compras, envíos ni combates accidentalmente.
La implementación debe distinguir tap de swipe (umbral inicial 55 px, eje dominante, probar en hardware) y evitar activaciones duplicadas.

| Vista | Contenido | Acción principal |
|---|---|---|
| Inicio | Hora, estado del vínculo | Continuar aventura |
| Aventura | Escena, misión, página narrativa | Explorar |
| Combate | Enemigo, vida, acciones paginadas | Atacar |
| Hermandad | Estado del vínculo, bandeja | Enviar señal |
| Oráculo | Narrativa breve, decisiones paginadas | Elegir |
| Herramientas | Pomodoro, Ideas, Ajustes en páginas | Abrir módulo |
| Pomodoro | Tiempo, estado | Iniciar/pausar |
| Ideas | Grabar, lista en vista separada | Grabar |
| Personaje | Nivel, vida y equipo | Ver inventario |

El prototipo web reproduce proporciones y navegación, no simula precisión física del dedo a menos que se calibre su tamaño. No confundir artes conceptuales con archivos de firmware.
