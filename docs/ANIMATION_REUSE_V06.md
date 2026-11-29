# Animación reutilizable por raza — propuesta v0.6
Requisito del dueño: minimizar recursos compartiendo animaciones entre castas de la misma raza. Tres bases anatómicas, nueve identidades visuales. No prometer que los archivos finales son idénticos: compartir poses no equivale a compartir todos los píxeles.

## Diseño
- Base por raza con proporciones comunes, lienzo, pivote de pies y anclajes de manos, cabeza, cola/orejas/cuernos, arma y efectos. Mantener silueta y cara diferenciables. No forzar una base entre razas si distorsiona arte.
- Crear biblioteca de poses/timing: idle, walk, interact, react (piloto); luego rest, cast, encounter, recover. Herramientas de autor pueden usar rig 2D o plantilla de poses; generar sprites pixel art offline con revisión manual. No exigir rig en tiempo real al ESP32.
- Variantes de pelaje/escamas, paleta, ojos, accesorios y vestimenta por casta. Cambios de color solo donde la geometría sea realmente común; panda requiere patrón de pelaje, no mera sustitución de color. Máscaras o capas de vestimenta y accesorios con pivote; alas plegadas solo si no complican colisiones/poses. Armas overlay en anclaje; 4 armas sin 36 sets completos. Si capas y transparencia no rinden, precomponer offline y almacenar por personaje.
- Interfaz y retratos separados; retratos expresivos propios de cada protagonista; escenas compartidas. El narrador devuelve cue permitido (clip, personaje, emoción, destino) no píxeles ni instrucciones arbitrarias.

## Presupuesto candidato
4 clips × 6 cuadros = 24 poses por raza, 72 poses maestras. Nueve personajes × 24 = hasta 216 cuadros finales si precompuestos; 80×96 RGB565+alfa 8 bits = 23040 B/cuadro, ~4.75 MiB total sin compresión (almacenamiento, no RAM simultánea). Una animación de 6 cuadros ~135 KiB; 3 personajes con un clip cada uno ~405 KiB más fondos/buffers. No cargar catálogo completo. La reutilización baja esfuerzo de autoría y pruebas, no garantiza reducción 3× de almacenamiento ni calidad equivalente. Medir flash real, PSRAM, heap interno y latencia. Formatos finales dependen de BSP/LVGL. Si precomposición produce mejor legibilidad, preferirla y cargar solo la escena. No duplicar por arma salvo clip especial imprescindible.

## Piloto y puerta de aprobación
1. Aprobar hoja de modelo de Ursak base y los tres personajes de oso (Tovan, Orven, Rhydan); frente/perfil/espalda/3-4, expresiones y anclajes.
2. Producir un idle de 4–6 frames común y tres variantes; verificar siluetas, costuras, ojos, ropa y pivote. Comparar capa runtime vs sprite precompuesto con misma escena, sin exigir un método antes de medir.
3. Probar walk/interact/reaction, 80×96 candidato, vista 410×502 a escala física; comparar 1 y 3 Raiders visibles. Verificar animación simultánea, Wi-Fi/TLS y toque.
4. Si se aprueba, replicar guía a Aethrakar y Lethari. No generar nueve hojas completas de clips antes del piloto. No declarar sprites definitivos hasta QA.

Manifiesto candidato: race_rig_id, base_id, caste_id, clip_id, frame_count, fps, loop, width, height, pivot, anchors, palette_id, asset_version, checksum, source/license. Cada variante referencia clip y timing; pruebas verifican dimensiones, pivote, duración, recursos válidos y fallback estático. No código productivo en esta etapa.

## Adenda v0.7
Variantes individuales de color de acento y emblema sin geometría nueva; paleta por máscara o preexportación en microSD si más eficiente. Ver STORAGE_VARIANTS_V07. Tres bases de movimiento y nueve siluetas de casta se conservan. Identidades no implican sprites únicos completos.
