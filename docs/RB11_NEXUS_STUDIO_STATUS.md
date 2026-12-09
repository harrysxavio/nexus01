# RB11 · NEXUS Studio · estado de implementación

Fecha: 2026-12-09. Trabajo: `RB11-NEXUS-STUDIO-01`. Base: `e47365efd09e9314b53a181b1bb27b8cf4bb9fd1`. Rama: `feature/rb11-nexus-studio`.

## Evidencia

- Host preflight: 14 GiB RAM detectados; 12 GiB MemAvailable; SSD raíz 422 GiB libres. CPU de servicio limitada a 30%; memoria a 256 MiB. No hubo carga de modelos.
- Servicios actuales: Tailscale operativo; Serve mantiene `/` → Ovis `127.0.0.1:7317`; servicio local adicional `127.0.0.1:8088`. No se tocaron esos servicios, firewall, SSH ni red.
- Paquete importado desde salida privada; SHA-256 `ba384c60b71e5458490d7f73688e5aac91a84d4c413f98114b4a2fd73bd628ee`, 4.920.013 bytes. Manifiesto SHA-256 `929a9695402c728b576cd8d62fb6a8bc2a623f809224d71ee3044327c92a4e7e`. Siete assets validados; FFmpeg 6.1.1 extrajo cuadros para ambos GIF a cache privado. Los archivos fuente permanecen intactos.
- Implementación: `tools/nexus-studio/` (Python estándar, HTML/CSS/JS local, SQLite, FFmpeg solo durante importación). La API sirve imágenes por hash, replays/evidencias, filtros y metadatos; las observaciones/status se registran fuera del repo. Adaptador web llama al CLI RM09 existente mediante subprocess con lista de argumentos, sin shell ni resolver duplicado.
- Autenticación: allowlist exacta de identidad `Tailscale-User-Login`, comprobación de mismo origen en escrituras, sin CORS; escucha verificada solo en `127.0.0.1:7318`. No se publican secretos ni el login.
- Importador rechaza traversal/absolutos, symlinks, excesos de tamaño, hashes incorrectos y reemplazos divergentes. Conserva ZIP original privado y no modifica Drive/GitHub.

## Pruebas ejecutadas

- `unittest` portal: 7/7 PASS (incluye importación real del ZIP, hash del paquete, siete assets, dos GIF, respuesta de API, allowlist, CSRF/origen, comentarios/estado sin tocar el archivo y simulador A/B con reinicio de proceso CLI, persistencia, resultados diferenciados, fallback/checkpoint y cero escritura de campaña).
- `py_compile`: PASS.
- `git diff --check`: PASS.
- Navegador automatizado: PASS en Playwright 1.65.3 + Chromium Headless Shell 159.0.8154.6, instalado en salida privada con autorización del propietario (sin escritorio ni paquetes de sistema). Interfaz escritorio/móvil, navegación, búsqueda, comparación, carga y SHA de siete assets, GIF y avance de cuadros/FPS, descarga ZIP/hash, fixture RM09 A, intervención/resultado, omisión, persistencia y reanudación; consola/página sin errores. Capturas e informe permanecen en salida privada.
- Servicio systemd de usuario: activo y habilitado (`nexus-studio.service`), usuario `harrys`, sin root; `/healthz` HTTP 200 tras reinicio. Límites: CPU 30%, memoria 256 MiB, tareas 16. Muestra inicial tras reinicio: 11.8 MiB y CPU 226 ms; después del QA headless, `MemoryCurrent` 31.9 MiB, `MemoryPeak` 41.4 MiB y CPU acumulada 3.8 s. Límites: 256 MiB / 30% / 16 tareas. Reinicio y recuperación: PASS. El gestor user-systemd rechazó opciones de aislamiento de mount/capabilities; se retiraron y no se afirma sandbox de filesystem.
- Tras el intento de configuración, el JSON Serve actual coincide byte a byte estructuralmente con el respaldo previo: PASS; no hubo cambio parcial. Tailscale Serve antes de cambio: respaldo privado de estado y configuración, verificado `/` → `http://127.0.0.1:7317`; permisos 0600. `tailscale serve --bg --set-path=/studio http://127.0.0.1:7318` fue rechazado (`Access denied: serve config denied`) sin privilegios. No ejecuté sudo ni cambié operador. Configuración sigue solo con `/` → Ovis. HTTPS tailnet de Ovis y HTTP local respondieron 200. Ruta del portal y HTTPS bajo `/studio/`: NOT_VERIFIED. Comando requerido para el propietario: `sudo tailscale serve --bg --set-path=/studio http://127.0.0.1:7318`.

## Alcance y bloqueos

- Primera biblioteca: solo siete recursos reales Ola 5; no inventa entradas para módulos vacíos.
- T01/Cámara C/CONTEXTO v004 son candidatos de revisión; K0 es estática, H01 no terminada; H02 bloqueada; fixtures RM09 no son reglas del juego ni escriben campaña; G01 permanece oculto.
- El layout v004 sigue mostrando R2 `(243,239)` mientras raster proyecta `(244,239)`; revisión RB07.
- Navegador real en escritorio/móvil: NOT_VERIFIED (no hay navegador/GUI/Playwright instalado; no se instalaron dependencias). La interfaz sí pasó pruebas HTTP/API headless.
- PR incremental: [#39](https://github.com/harrysxavio/nexus01/pull/39), abierto para RB10; no auto-merge.

## Delta RB11 — biblioteca integral del portal (2026-12-09)

- Trabajo: `RB11-STUDIO-LIBRARY-01`. Base vigente después de PR #41/#42: `d0f02414a8f4421596f326667e34986c777457d9`. La rama incremental de esta entrega se mantiene separada de `main`.
- Drive RuneBoy: listado remoto de solo lectura 643 archivos / 662.660.520 bytes. El espejo local ya contenía los 643; verificación completa PASS, transferencias nuevas 0, divergencias 0. GitHub `main`: 378 archivos rastreados. Se conserva el paquete privado como fuente separada con 7 registros.
- Catálogo generado en almacenamiento privado: 1.028 referencias / 668.084.924 bytes; Drive 643, GitHub 378, paquete privado 7. Por disciplina: RB01 111, RB02 144, RB03 47, RB04 457, RB05 38, RB06 14, RB07 27, RB08 14, RB10 146, RB11 23 y 7 sin disciplina confirmada. No son conteos de recursos lógicos únicos.
- Estado de catálogo: 1 aprobado respaldado, 2 bloqueados, 12 candidatos, 4 en revisión y 1.009 sin clasificación/estado confirmados. Este campo representa evidencia fuente disponible; no constituye aprobación nueva. Se detectaron 29 grupos de SHA idéntico (30 referencias extra) y 52 grupos de nombre repetido (172 referencias extra); no se confunden ambos criterios.
- Implementación: índice normalizado v001, filtros por disciplina/raza/casta/entidad/categoría/estado/origen/versión/tipo, búsqueda, paginación de 24, carga diferida, miniaturas, comparación, vistas reales RB01/RB05, controles de GIF/cuadro, documentación en texto escapado, evidencias, descargas y exportación de revisión. El adaptador del simulador conserva el CLI/Store RM09 existente.
- Sincronización: botón manual y timer de usuario diario configurable, con `nice` 10, CPU máx. 30%, RAM máx. 1 GiB para job (servicio Studio conserva 256 MiB), 16 tareas y una ejecución a la vez. Sync completado contra commit `d0f02414a8f4421596f326667e34986c777457d9`: Drive 643 detectados/643 verificados/0 copiados/0 divergentes; catálogo 1.028. Operaciones Drive limitadas a lectura y copia remota→local para futuros archivos ausentes. No se tocó Serve, Ovis, firewall, SSH ni puertos.
- Revisión: observaciones y solicitudes persistentes en SQLite privado, append-only, ligadas a SHA exacto y exportables; estados del portal y decisiones locales se mantienen separados de la aprobación oficial. No se escriben binarios, Drive, GitHub, campañas ni PR desde el portal.
- Pruebas: portal `unittest` 13/13 PASS, incluida importación real del ZIP privado y extracción GIF; RM09 aceptación/adaptador 12/12 PASS, incluyendo los 46 vectores de referencia; `py_compile` y `git diff --check` PASS. Chromium Headless Shell/Playwright verificó dashboard 1.028, paginación/hashes, RB01, RB05, Animation Lab (139 recursos animados), comparación, revisión y persistencia, exports, simulador fixture, pantalla móvil y cero errores de consola. HTTPS Serve Studio/health 200; Ovis root 200; loopback anónimo 401 por allowlist. Capturas e informes permanecen privados.
- Revisión del paquete histórico: su hash de layout v004 es del commit `2cb21cde272f4488a64d029d37f9f538b10eff10`; el importador ahora valida el blob histórico exacto y registra ese commit, sin reemplazarlo por la versión más nueva del layout.
- Servicio observacional final tras Chromium tailnet: NEXUS Studio y timer activos; memoria `MemoryCurrent` 32.98 MB (~31.45 MiB), CPU acumulada 6.00 s, límites activos 256 MiB/30%/16; sin carga de modelos. Host mantuvo ~12 GiB MemAvailable y 421 GiB libres en SSD. Estado de sincronización queda en salida privada.
- Limitaciones: 1.009 registros siguen sin clasificación/estado fuente confirmados, siete sin disciplina; el motor RM09 sigue siendo demostración con fixtures; no se altera canon ni aprobación. H01/H02 mantienen las limitaciones/puertas existentes. Las capturas headless no sustituyen aprobación perceptual ni prueba en dispositivo físico.
- Revisión RB10: PR incremental [#43](https://github.com/harrysxavio/nexus01/pull/43) para código, pruebas y documentación; no incluye el espejo, binarios privados, catálogo/DB generados, capturas ni URLs privadas. No se fusiona automáticamente.
