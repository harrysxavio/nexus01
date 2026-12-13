# Entrega de dirección a RB10 · 12 de diciembre de 2026

Código desplegado f395b2c5c39c8dd76523535e5b0d1b48627ebe0e sobre 1ede7c1. Identificador e3e90e400b3a6eef01d03ba6ae2b09cc09e4f62966bfc8c425ba3141837a9fca. [Corte operativo comprobado](https://github.com/harrysxavio/nexus01/blob/c2758296d68f2282cdb2b30e0227c941d825713a/operational/studio-state.json). Los commits posteriores de evidencia no cambian el ejecutable.

## Dónde probar

- [Inicio móvil](390-inicio.png), [360](360-inicio.png) y [escritorio](1366-inicio.png). Novedades → [abrir y reproducir](390-detalle.png). Revisar → Mis solicitudes → [meditación](390-meditacion.png). La comparación muestra los lienzos originales. Usar el GIF comparativo para evaluar amplitud.
- Jugar → [Santuario](game-santuario.png) → Que Tovan decida. Posada → [Maela](game-maela.png), [Tovan](game-tovan.png), [Ivar](game-ivar.png). Preguntar y sugerir mediación → [mesa](game-mediate.png). Jugar otra vez, observar y sugerir custodia → [sobre](game-guard.png). Estos recorridos no generalizan la voluntad de los NPC.
- Combate rápido → [esquiva](game-A.png), [defensa](game-B.png), observar y [barrera](game-G01.png). Daño y reserva observados respectivamente 0/1, 3/1, 3/1 y 1/0. Mantener D06 bloqueada. Expresiones de Ivar y guardias rechazadas excluidas de la producción.

## Evidencia y límites

Chromium limpio sobre la ruta HTTPS desplegada en 390×844, 360×800 y 1366×800. Sin desborde horizontal en las cinco vistas medidas. La ficha abrió sin pasar por la biblioteca y avanzó desde el primer PNG al reproducir. Un error 503 simulado tras navegar a Posada mantuvo la pantalla activa. Tiempo desde navegación hasta primera novedad visible en una ejecución por tamaño, antes en f47bb40 y después en f395b2c, respectivamente 11,54→1,24 s, 8,80→1,19 s y 9,24→1,18 s. Caché y carga concurrente variables. Pico observado del servicio de 104251392 bytes. Sin medición física ni de FPS sostenidos.

Las capturas de juego usan el frontend y recursos HTTPS desplegados con POST dirigidos exclusivamente a una instancia de la misma implementación de juego en SQLite aislado. Chromium táctil 360×800. Se verificó cada página contra el contenedor y los controles, 41 y 34 iteraciones de lectura y decisión. El ritmo largo requiere revisión humana. Pruebas con paquete privado configurado en NEXUS_STUDIO_SOURCE_ZIP y entorno de proyecto, `python -m unittest discover -s tests`, 102 correctas. El caso C07 detectó 16 combinaciones de corrupción y ahora todas son rechazadas. Las pruebas de fallo de publicación usan dobles aislados. El canal real publicó y se verificaron 13 fragmentos por SHA. Sin prueba destructiva de desconexión real.

772 recursos de Drive, 471 del repositorio y 7 del paquete. 31 grupos de SHA duplicado conservados. Los 1250 recibos incluyen SHA local, 772 con contraste remoto MD5 y bytes, 192 con coincidencia explícita de manifiesto consignada. El resto carece de esa prueba en el recibo. [Matriz dimensional](dimensiones.json) con 110 coincidencias y 543 sin prueba completa, incluidos atlas sin criterio por celda. Dos hojas QA de 1290×680 contienen comparativas 410×502. El contrato exacto de evidencia prevalece sobre el nombre. Ningún reescalado ni aprobación implícita.

## Relevo

RB10 dirige desde [AGENTS](../../../AGENTS.md), [AVANZA](../../../.agents/skills/nexus-avanza/SKILL.md), las fichas por rol y los issues. RB11 mantiene un solo escritor de Studio, RM09 y SQLite. Fuentes sincronizadas y ejecutable se identifican por separado. Para una entrega, verificar el checkout limpio y respaldar SQLite y evidencias, sincronizar y auditar, desplegar el commit revisado en el checkout de Studio, reiniciar solo la unidad de usuario nexus-studio y comparar build, navegador, recibos y proyección remota. Para revertir, volver al commit de runtime anterior c20c95b y reiniciar la misma unidad conservando el ledger. El respaldo solo se restaura ante pérdida verificada con autorización.

- A y D parciales. Sesiones independientes aportaron cambios y pruebas. El lector AVANZA detectó el corte desactualizado y comprobó enlaces al terminar. Falta repetir en clientes externos y modelos menores.
- B verificado retrospectivamente en #102 con decisión 19 y cierre. Sin recepción nueva acreditada para #123–126. RB08 y RB01 deben validar #100 y #101. RB05 y RB01 custodian Ivar. No repetir aprobaciones.
- C verificada recepción del espejo existente. No se simuló una creación remota. E recorridos probados con aislamiento indicado. F propuesta #103 conservada como backlog. G reintentos probados en aislamiento y publicación real verificada. No certificar autonomía total ni aceptación del juego.
- RB10 prioriza #118, revisión perceptual, contratos pendientes #106 y confirmaciones de los custodios. El paso a Jugable-01 requiere evaluación del propietario. Sin audio ni firmware.
