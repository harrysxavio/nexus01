# Biblia artística y animación v0.4 — dirección aprobada, recursos candidatos

## Dirección
Pip-Boy y fantasía oscura: negro AMOLED #050806, verde fósforo #A3EF79, bosque #18281B, runa #507D46, oro antiguo #C4A46B. Pixel art detallado (opción B aprobada; 32-bit es referencia estética, no profundidad de color obligatoria), sombras y siluetas claras, brillos puntuales. Personajes antropomorfos con anatomía coherente, ropa medieval, sin logos de terceros. UI de alto contraste, textos vivos separados de arte. Marco rúnico fino, esquinas mágicas dentro de margen seguro; no reducir área táctil. Emblema candidato: ojo/estrella arcana sobre círculo abierto de runas, representa observación y membresía extensible, no número fijo de personas. [Emblema](../design/v03/emblem.svg), [siluetas](../design/v03/raiders.svg), [escena](../design/v03/scene.svg). Son referencias vectoriales originales simplificadas, no arte final aprobado.

## Movimiento: como mascota virtual, pero narrativo
Separar fondo estático, capa ambiental, Raider, accesorio/arma, efecto y UI. Máquina de estados IDLE / WALK / INTERACT / REACT / REST / CAST / BATTLE / VICTORY / RECOVER. No mover continuamente el texto o botones. El Raider aparece en Santuario (escena tranquila), Aventura, Encuentro, Personaje y Campamento; no obligar a mostrarlo en reloj/Pomodoro/ideas. El personaje respira, parpadea, cambia postura; caminata corta entre puntos predefinidos; interactúa con fuego, libro, objeto o compañero. No animación sin razón que modifique progreso. Reproducir acciones al resolver decisiones, no antes.

| Clip | Propuesta inicial | Uso |
|---|---|---|
| idle | 4–6 frames, 3–5 fps | Respiración/parpadeo en bucle |
| walk | 6–8 frames, 6–10 fps | Traslado con coordenadas, no joystick |
| interact | 4–6 frames, 5–8 fps | Inspección/objeto |
| react | 3–5 frames, 5–8 fps | Alegría, miedo, sorpresa |
| rest | 4 frames, 2–4 fps | Campamento |
| cast / battle | 6–10 frames, 6–10 fps | Secuencia una vez, luego reacción |
| recover | 4–6 frames | Resultado |

Pausar bucles fuera de vista, durante pantalla apagada y en ahorro energético. Opción reducir movimiento y saltar animaciones (sin perder texto/resultado). El resultado debe estar guardado antes de animar; al reiniciar, mostrar resultado ya resuelto, no repetir recompensas. El servidor nunca transmite vídeo; envía IDs de cues válidos, el dispositivo reproduce recursos locales. El backend no tiene que funcionar para animaciones.

## Pipeline de sprites
Aprobar una hoja modelo por personaje (frontal, perfil, tres cuartos, espalda, paleta, altura, rasgos y accesorios), una escena maestra y reglas de iluminación. Crear sprite base candidato 80×96 px, escalar ×2 por vecino más cercano; retrato 128×128 candidato. Misma cuadrícula, pivote a nivel de pies, transparencia, nombres consistentes, sin recortar cada frame de forma distinta. Separar armas como overlays si la dirección de arte permite evitar combinaciones 3×4×N; en caso contrario limitar acciones visuales iniciales. Versionar fuentes y exportaciones, manifiesto con dimensiones/pivote/frames/fps/loop, autor/licencia, hash. Dirección B aprobada; no generar catálogo completo hasta aprobar hoja modelo, paleta y un clip piloto.

## Presupuesto preliminar
RGB565 410×502 = 411,640 bytes (~402 KiB) por buffer completo; dos = ~804 KiB. Un frame 80×96 RGB565 = 15,360 bytes; 8 frames = 120 KiB sin alfa. Con alfa de 8 bits, +60 KiB por clip de 8. No precargar todos los clips/escenas; caché pequeña, carga por escena desde flash o microSD si se confirma disponibilidad. Evitar GIF completo como formato final por decodificación/memoria; usar cuadros indexados o binarios compatibles con LVGL/BSP. Renderizar regiones modificadas, medir ancho de banda, RAM libre, fps, audio simultáneo y consumo. Objetivos provisionales: 6–10 fps de personaje, UI reactiva, escena estática si batería baja. No declarar rendimiento real hasta probar placa.

## Demo
[scene-demo.html](../design/v03/scene-demo.html) demuestra movimiento por capas con SVG/CSS y acciones simuladas, no reproduce las limitaciones exactas del ESP32. Arte de demo es provisional. Siguiente paso: producir y aprobar una sola hoja sprite definitiva de un Raider antes de escalar.

## Adenda v0.5
Razas anteriores de los SVG y demo v0.3 son históricas. Arte vigente en revisión: [CASTE_ART_V05](CASTE_ART_V05.md). Nueve protagonistas confirmados en v0.6; tres bases de movimiento por raza. Piloto de las tres castas Ursak antes de escalar. Ver ANIMATION_REUSE_V06.md.

## Adenda visual v0.13
Dirección aprobada y referencia obligatoria: ART_BIBLE_V013.md. Primer piloto de 6 idle / 8 walk, retrato y composición 410×502, pendientes QA; no confundir ancla indexada del repo con paquete completo.


## Aclaración de caminata lateral 4×4
Para una solicitud de caminata bípeda en hoja 4×4, consultar el [contrato de 16 cuadros](CHARACTER_RIG_STANDARD.md#caminata-bipeda-lateral-44--contrato-de-16-cuadros). En ese contexto, 4×4 significa dieciséis cuadros consecutivos en una sola vista lateral; no cuatro direcciones. Esta guía no reemplaza el conteo, timing ni la aprobación de los clips registrados en manifiestos existentes, ni se aplica a cuadrúpedos.
