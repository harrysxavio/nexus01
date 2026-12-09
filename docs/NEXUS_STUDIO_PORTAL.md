# NEXUS Studio — portal privado de desarrollo y validación

Fecha: 2026-12-09. NEXUS Studio es una herramienta operativa de lectura, revisión y prototipos. **No tiene autoridad sobre canon, reglas, propiedad de disciplinas, aprobación de arte, estado de PR ni fusión. RB10 continúa dirigiendo RuneMotion.**

## Estado de la biblioteca

El paquete privado `RB11-Ola5-L1-visual-review-20261209.zip` se conserva como una fuente separada con sus siete recursos, manifiesto, HTML offline y capturas A/B/O. Sus binarios permanecen fuera de GitHub.

El catálogo derivado combina el `main` verificado de GitHub, el espejo privado de Drive RuneBoy y el paquete de revisión. La actualización real más reciente del 2026-12-09 encontró 378 archivos versionados en GitHub, 643 archivos en Drive (662.660.520 bytes, aproximadamente 632 MiB) y 7 entradas del paquete: 1.028 referencias de catálogo y 668.084.924 bytes en total. Las cifras cuentan referencias/archivos, no recursos lógicos únicos.

Por disciplina: RB01 111, RB02 144, RB03 47, RB04 457, RB05 38, RB06 14, RB07 27, RB08 14, RB10 146, RB11 23; siete referencias sin disciplina confirmada. El índice observó 532 imágenes, 139 recursos animados, 489 miniaturas y 1.009 referencias sin estado confirmado. Hay 29 grupos con SHA idéntico entre rutas (30 referencias extra) y 52 grupos de nombres repetidos (172 referencias extra); nombres iguales no se consideran duplicados binarios. Clasificación y estado se derivan solo de evidencia disponible, y los registros desconocidos siguen visibles.

El portal ofrece Dashboard, módulos RB01–RB08/RB10/RB11, Simulador RuneMotion, Descargas e Historial. Incluye búsqueda y filtros paginados, vistas de personajes y bestiario, recursos visuales reales, comparación, detalles de imagen/animación, documentación escapada como texto, manifiesto normalizado, evidencia y revisión humana. Los módulos muestran el contenido real del catálogo, no datos inventados.

El catálogo se actualiza manualmente desde la interfaz y mediante una unidad de usuario programable diariamente. El sincronizador actualiza GitHub y consulta Drive en solo lectura, verifica los recursos ya espejados, recupera únicamente rutas nuevas, conserva divergencias y genera catálogo/miniaturas derivados fuera del repo. La unidad ejecuta con prioridad baja, un job a la vez, y límites de recursos; no corre cargas intensivas continuamente.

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

El propietario confirmó acceso privado desde computador y autorizó la ruta aditiva `/studio/`. Serve conserva `/` → Ovis `127.0.0.1:7317` y enruta `/studio/` al servicio local `127.0.0.1:7318`, dentro de Tailscale. No se utiliza Funnel ni se exponen puertos públicos.

## Incorporación de futuras entregas RB01–RB11

1. La disciplina responsable conserva su fuente y manifiesto existentes; no se impone un esquema nuevo a inventarios actuales.
2. RB11/producción prepara un paquete privado de los recursos autorizados para revisión con identificador, propietario/disciplina, versión, fecha, origen, estado fuente, observaciones, hash, dimensión y PR cuando esos datos estén respaldados. Los ausentes se muestran como “no indicado”, nunca se infieren por nombre.
3. El importador valida estructura, límite de bytes, rutas, estados de aprobación, hash SHA-256 y manifiesto. No sobrescribe una importación divergente.
4. El importador escribe solamente en la salida privada. El PR entrega código, manifiestos de publicación autorizados, pruebas y documentación; no agrega binarios salvo autorización de publicación expresa.
5. RB10/propietario revisa en Studio y registra comentarios/decisiones. Este registro no edita la fuente ni fusiona el PR. La fuente de verdad permanece en los documentos y ramas revisados del proyecto.

El catálogo generalizado indexa fuentes con adaptadores de solo lectura; no se ofrecen imports arbitrarios. Nuevas reglas de clasificación requieren evidencia y cambios revisables. Las observaciones y solicitudes quedan en SQLite privado, separadas de las decisiones oficiales, y se pueden exportar sin modificar archivos fuente.

## Mantenimiento y verificación

- Instalación: `tools/nexus-studio/deploy/install_user_service.py`; guarda backup si va a reemplazar unidad o allowlist. Luego `systemctl --user daemon-reload` y `systemctl --user enable --now nexus-studio.service`.
- Salud local: `curl -fsS http://127.0.0.1:7318/healthz`.
- Estado/logs: `systemctl --user status nexus-studio.service`; `journalctl --user -u nexus-studio.service`.
- Datos: directorio privado de salida; `package-ola5/` original solo lectura, `state/studio.sqlite3` observaciones y `simulator/sessions/` demos fixture.
- Pruebas: `python3 -m unittest discover -s tests/nexus_studio -v`; con acceso al paquete real, definir `NEXUS_STUDIO_SOURCE_ZIP` para comprobar importación, SHA, cuadros GIF y API.
- Recuperación: systemd reinicia ante fallo; los estados de revisión y bases fixture usan SQLite `synchronous=FULL`. Para actualizar, registrar el commit revisado y preservar datos privados. No borrar datos al actualizar.

## Verificación ampliada (2026-12-09)

- El espejo Drive contiene 643/643 archivos presentes y verificados; la actualización más reciente no requirió recopiarlos. GitHub estaba en `d0f02414a8f4421596f326667e34986c777457d9` (378 archivos rastreados).
- Playwright 1.65.3 + Chromium Headless Shell 159.0.8154.6 validó escritorio y móvil, paginación, SHA real, RB01, RB05, 139 GIF/animaciones reales, navegación por cuadros, comparación, documentos, observaciones persistentes, exportación y simulador RM09 fixture; no se registraron errores de consola.
- Pruebas actuales: 13 del portal (incluida importación/hash/GIF del ZIP privado) y 12 de aceptación/adaptador RM09; Python compile y `git diff --check` PASS. El importador verifica la versión histórica exacta del layout v004 del paquete mediante el blob de Git; no la sustituye por la revisión actual.
- HTTPS privado respondió 200 para Studio y salud; Ovis `/` respondió 200. En loopback, Studio responde 401 sin el encabezado de identidad Serve, como exige el diseño.
- Quedan siete referencias sin disciplina confirmada y 1.006 con estado desconocido. La disponibilidad o importación de un recurso no equivale a aprobación. Las decisiones oficiales de H01/H02 y RuneMotion no se cambian en el portal.
- Capturas, SQLite, espejo, catálogo y resultados del navegador permanecen privados y no se agregan al repositorio.


## Actualización RB10 — plataforma oficial (2026-12-09)
El propietario confirma personalmente el acceso privado desde su PC. PR #38/#39 fusionados. Mantener acceso existente y no reconfigurar Serve. [Estándar operativo v001](RB10_NEXUS_STUDIO_STANDARD_V001.md) rige el catálogo derivado por recurso/revisión y los eventos humanos separados de la aprobación fuente. R2 erratum #35, K0 gate #36/#37 habilitado para candidato H01; H02 v005 permanece bloqueada. No segundo portal ni URL privada en documentación pública.
