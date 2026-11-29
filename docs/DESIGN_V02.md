# RUNE-BOY — diseño v0.2, propuesta para aprobación humana

Estado: EN REVISIÓN. No comenzar firmware, servicios ni agentes de implementación hasta aprobación explícita del dueño. Esta propuesta prevalece sobre UX v0.1 y el prototipo histórico cuando exista discrepancia; no equivale a autorización de implementar.

## Alcance y no objetivos
Dos hermanos, artefactos vinculados, mundo original Eldrath, cooperación asíncrona por turnos. Aventura clásica local y Oráculo IA opcional; cooperación remota sin IA posible con servidor. Reloj, Pomodoro, grabadora de ideas local; IA opcional para transcripción/resumen. No introducir nuevas apps, tienda, monetización ni mecánicas de productividad obligatorias. La primera entrega debe ser extensible; el hermano podrá añadir módulos.

## Sistema táctil
410×502 px, diagonal 2.06 pulgadas, área teórica 33×40.5 mm, ~315 ppi. Margen horizontal 24 px, objetivo interactivo mínimo 88×88 (~7 mm), preferido 100–120 cuando haya espacio. Separación entre acciones al menos 12 px; si dos acciones no caben, paginar. Cabecera informativa de 60 px, acciones de ancho completo 362 px. Texto 24–28, títulos 30–36, reloj 72–84. Los SVG emplean 12 px de separación entre acciones y navegación; verificar recorte inferior y esquinas. Texto secundario de 22 px solo como excepción no interactiva. Negro #050806, verde #A3EF79, bosque #18281B, runas #507D46, oro #C4A46B. Arte original de grabado/pixel art, sin personajes o símbolos copiados. Sin scanlines sobre texto. No depender solo del color.

## Navegación
Raíz ordenada Hermandad / Santuario / Aventura / Herramientas; izquierda avanza, derecha retrocede, extremos no circulares. Desde Santuario, gesto arriba abre personaje y abajo panel rápido. Flechas y botón Inicio equivalentes; acceso visible a personaje y panel rápido mediante una página secundaria de Inicio o menú de herramientas. Dentro de un módulo, horizontal pagina vistas hermanas, vertical desplaza texto/listas o abre detalle solo en vistas no desplazables señalizadas. Atrás cierra detalle, Inicio regresa al Santuario. Umbral inicial 55 px horizontal, 70 px vertical, eje dominante 1.3, ajustar en hardware. Un gesto = una acción; cancelar click posterior; no activar botones en pointerdown. No navegar mientras graba o confirma; mostrar salida explícita. Nunca lanzar acciones de juego o envío por swipe.

## Inventario de vistas y flujos
- SANTUARIO: Inicio: hora, vínculo, continuar.
- ELDRATH: Aventura: deslizar para misión y modo.
- MISIÓN: Misión: cooperación asíncrona.
- COMBATE: Combate: otras acciones en siguiente página.
- HERMANDAD: Hermandad: estados reales del servidor.
- HERRAMIENTAS: Herramientas: acceso a utilidades.
- POMODORO: Pomodoro: deslizar a configuración.
- MEMORIAS: Ideas: IA opcional, no automática.
- EL ORÁCULO: Oráculo: ejemplo narrativo, no IA real.
- PERSONAJE: Personaje: acceso desde inicio.
- PANEL RÁPIDO: Panel rápido: Wi-Fi, brillo, sonido.
- MODO AVENTURA: Modo: elección explícita.
- Aventura: mapa → misión → decisiones → combate → resultado → guardado. Páginas de combate: atacar/defender, magia/objeto; no ejecutar al cambiar página. Inventario como lista desplazable.
- Hermandad: estado → señal o mensaje → confirmar envío → pendiente/enviado/fallo; misión conjunta muestra de quién es el turno, no exige simultaneidad.
- Ideas: grabar → detener → reproducir/guardar o descartar con confirmación → biblioteca. Modo local por defecto; transcripción IA únicamente con consentimiento y red/proveedor configurado.
- Pomodoro: iniciar/pausar → descanso → completar; configuración e historial en páginas hermanas. Reloj continúa durante navegación.
- Oráculo: selector clásico/IA antes de campaña, narración breve paginada, dos decisiones grandes, entrada libre opcional por voz en vista separada. Sin red mostrar opción clásica; no inventar estado sincronizado.

## Criterios de aceptación antes de implementación
1. Dueño aprueba estructura, estética, modos y alcance. Revisar las 12 vistas en design/overview.svg y variantes de listas, errores, grabación, confirmación y conexión en una segunda revisión.
2. Evaluar a escala física 33×40.5 mm y después en dispositivo: medir hitboxes, separación y esquinas; 10 intentos por control con ambos usuarios, registrar errores y objetivo provisional ≥95% de aciertos globales sin acciones involuntarias críticas. Si falla, agrandar o paginar.
3. Probar gestos izquierda/derecha/arriba/abajo y alternativa tap; no conflictos con scroll, grabación ni confirmaciones.
4. Confirmar hardware y BSP del modelo exacto, versiones de LVGL y ESP-IDF, consumo, RAM y audio. No fijar pines sin fuente oficial.
5. Resolver alojamiento, autenticación, emparejamiento y proveedor IA autorizado sin asumir API gratis. No bloquear modo clásico por ello.

## Etapas posteriores (no autorizadas aún)
A. Diseño aprobado y revisión de casos límite. B. BSP y prueba táctil física. C. Core modular y herramientas autónomas. D. Motor RPG determinista y campaña. E. Backend seguro, cola idempotente, turnos y sincronización. F. Oráculo opcional, voz, permisos. G. Pruebas integrales y documentación para extender módulos.

Cada etapa requiere PR, pruebas y registro de decisiones. Nunca declarar completo un módulo simulado. Repositorio público: sin secretos, datos privados ni grabaciones.

## Decisiones pendientes de aprobación
Navegación espacial, nombres de mundos/clases, número de misiones, recompensas opcionales, hosting y proveedor IA, estilo final de ilustraciones. Los SVG son guía de composición, no arte final ni prueba de usabilidad. El usuario tiene última palabra.
