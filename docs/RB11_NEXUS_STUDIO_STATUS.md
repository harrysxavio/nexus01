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
