# NEXUS Studio — portal privado de desarrollo y validación

Fecha: 2026-12-09. NEXUS Studio es una herramienta operativa de lectura, revisión y prototipos. **No tiene autoridad sobre canon, reglas, propiedad de disciplinas, aprobación de arte, estado de PR ni fusión. RB10 continúa dirigiendo RuneMotion.**

## Primera versión

La carga inicial corresponde únicamente al paquete privado `RB11-Ola5-L1-visual-review-20261209.zip` (4.920.013 bytes; SHA-256 `ba384c60b71e5458490d7f73688e5aac91a84d4c413f98114b4a2fd73bd628ee`). Contiene siete recursos reales, manifiesto, HTML offline y capturas A/B/O del CLI RM09. Los hashes de los siete recursos se validan al importar. Los binarios y las capturas se alojan fuera de GitHub.

El portal ofrece Dashboard, módulos RB01–RB08/RB10/RB11, Simulador RuneMotion, Descargas e Historial. Módulos sin recursos permanecen vacíos y lo dicen expresamente. Biblioteca visual, búsqueda, filtros, comparador, vista por hash, controles GIF, evidencias y registro de observaciones/estado se limitan a lo importado.

## Estado del contenido inicial

- **T01:** candidato visual; no se convierte en aprobado al importarlo.
- **Cámara C y CONTEXTO v004:** material real de revisión; el layout sigue bajo RB07.
- **K0:** Hilandera estática candidata. H01 no está terminada y depende de aceptación RB05/RB08.
- **K1/K2:** lámina diagnóstica. K2 v003 está bloqueada; no se interpola ni se usan ROIs como máscaras.
- **RM09:** adaptador web que llama al CLI existente. Fixtures SQLite separadas, reanudables; sin escritura de campaña ni otro resolver.
- **G01:** permanece oculto.
- **R2:** el raster proyecta `(244,239)` y el overlay/layout conservado indica `(243,239)`. El portal expone la observación para RB07, no corrige el layout.

## Acceso, autenticación y límites de host

El servicio está diseñado como unidad systemd de usuario (`harrys`) en loopback `127.0.0.1:7318`, con reinicio por fallo y límites de 30% CPU, 256 MiB RAM y 16 tareas. Consume solo Python estándar; FFmpeg local procesa los GIF al importar. No expone el puerto a LAN ni Internet, no usa Funnel ni GPU, no comparte entorno de Python con DON, no usa modelos y no toca el puerto `7317` de Ovis.

La autenticación compara `Tailscale-User-Login` que Tailscale Serve inserta en la solicitud con una identidad allowlisted del propietario. La unidad systemd del usuario se ejecuta sin root, con límites CPU/RAM/tareas y `NoNewPrivileges`; este gestor de usuario no permitió el sandbox de mount/capabilities, por lo que la unidad no reclama aislamiento filesystem. El API solo entrega rutas fijas del catálogo y no acepta rutas arbitrarias. La app solo confía esos encabezados porque escucha en localhost; exige mismo origen para comentarios/estados y no habilita CORS. El registro en SQLite se guarda fuera de Git, bajo el directorio privado de salida; los binarios se leen en solo lectura. Serve retira encabezados de identidad falsificados antes de pasarlos al backend y solo los añade al tráfico privado Serve, según [Tailscale Serve: identity headers](https://tailscale.com/docs/features/tailscale-serve).

URL prevista: `<ruta privada tailnet>/studio/`. La ruta existente `/` se conserva para Ovis en `127.0.0.1:7317`; el portal no debe cambiar ni sustituirla. La ruta aditiva `/studio/` requiere autorización separada para modificar la configuración Serve. Hasta entonces solo son verificables el servicio loopback y el código; la URL tailnet no está activa.

## Incorporación de futuras entregas RB01–RB11

1. La disciplina responsable conserva su fuente y manifiesto existentes; no se impone un esquema nuevo a inventarios actuales.
2. RB11/producción prepara un paquete privado de los recursos autorizados para revisión con identificador, propietario/disciplina, versión, fecha, origen, estado fuente, observaciones, hash, dimensión y PR cuando esos datos estén respaldados. Los ausentes se muestran como “no indicado”, nunca se infieren por nombre.
3. El importador valida estructura, límite de bytes, rutas, estados de aprobación, hash SHA-256 y manifiesto. No sobrescribe una importación divergente.
4. El importador escribe solamente en la salida privada. El PR entrega código, manifiestos de publicación autorizados, pruebas y documentación; no agrega binarios salvo autorización de publicación expresa.
5. RB10/propietario revisa en Studio y registra comentarios/decisiones. Este registro no edita la fuente ni fusiona el PR. La fuente de verdad permanece en los documentos y ramas revisados del proyecto.

La versión inicial admite solamente el esquema del paquete Ola 5. Un nuevo formato de lote o disciplinas debe incorporarse mediante cambio revisable del portal, no habilitando imports arbitrarios.

## Mantenimiento y verificación

- Instalación: `tools/nexus-studio/deploy/install_user_service.py`; guarda backup si va a reemplazar unidad o allowlist. Luego `systemctl --user daemon-reload` y `systemctl --user enable --now nexus-studio.service`.
- Salud local: `curl -fsS http://127.0.0.1:7318/healthz`.
- Estado/logs: `systemctl --user status nexus-studio.service`; `journalctl --user -u nexus-studio.service`.
- Datos: directorio privado de salida; `package-ola5/` original solo lectura, `state/studio.sqlite3` observaciones y `simulator/sessions/` demos fixture.
- Pruebas: `python3 -m unittest discover -s tests/nexus_studio -v`; con acceso al paquete real, definir `NEXUS_STUDIO_SOURCE_ZIP` para comprobar importación, SHA, cuadros GIF y API.
- Recuperación: systemd reinicia ante fallo; los estados de revisión y bases fixture usan SQLite `synchronous=FULL`. Para actualizar, registrar el commit revisado y preservar datos privados. No borrar datos al actualizar.

## Pendientes

- Autorización específica recibida para Tailscale Serve `/studio/`; cambio pendiente de privilegios administrativos. Respaldo de Serve guardado y validado antes del intento. La ruta Ovis no cambió.
- Revisión del portal y del paquete por RB10; revisar layout/R2 con RB07 y las puertas de H01/H02 con RB05/RB08.
- UI headless verificada con Playwright 1.65.3 + Chromium Headless Shell 159.0.8154.6 desde loopback `/studio/`: escritorio y 390 px móvil, navegación, filtros, comparación, siete imágenes/SHA, GIF nativo y cuadros, descarga SHA, simulador RM09 con persistencia/skip/reanudación; sin errores de consola. Instalada solo en salida privada. HTTPS `/` de Ovis devolvió 200. La ruta HTTPS `/studio/` aún no pudo validarse: aplicar el comando `sudo tailscale serve --bg --set-path=/studio http://127.0.0.1:7318` en el host, después de conservar el respaldo privado previo. El intento sin sudo fue rechazado y no modificó Serve.
- PR separado [#39](https://github.com/harrysxavio/nexus01/pull/39), abierto a revisión de RB10; no fusionado automáticamente.


## Actualización RB10 — plataforma oficial (2026-12-09)
El propietario confirma personalmente el acceso privado desde su PC. Esto sustituye estados históricos NOT_VERIFIED de ruta/acceso; RB10 no comprobó el host. PR #38/#39 fusionados. Mantener acceso existente y no reconfigurar Serve. [Estándar operativo v001](RB10_NEXUS_STUDIO_STANDARD_V001.md) rige generalización incremental de este portal: manifiestos/adaptadores, catálogo por recurso/revisión, eventos humanos separados de aprobación fuente, migración preservando siete assets, observaciones y sesiones. El importador actual admite solo Ola5; la ampliación es encargo RB11, no afirmación de implementación. R2 erratum #35, K0 gate #36/#37 habilitado para candidato H01; H02 v005 permanece bloqueada. Mantener evidencia histórica de paquete, actualizar vista actual. No segundo portal, no cambios de infraestructura. URL privada no se vuelve a publicar en documentación pública.
