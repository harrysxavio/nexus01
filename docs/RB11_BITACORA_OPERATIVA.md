# RB11 — Bitácora operativa

## Estado vigente — 2026-12-17

- Rama de recuperación: `feature/rb11-346-runtime-recovery-final`.
- Base de trabajo y despliegue de código: `f6d2860632a1b8f7eb709ac1544dfd9cd1b86a6d`.
- Código desplegado en Studio: `9e8ccfc5f766c3e4ff93d1f04b3e4c36236e08b1` (PR #349 listo para revisión; contiene los commits de #348, que se cerró como duplicado consolidado).
- Main recibido por el sincronizador: `5a277014c158b3990663bbb21e52447728a690e8`.
- Drive: lectura `drive.readonly`; inventario completado sin reautenticación. 1.164 rutas remotas verificadas por tamaño y MD5; SHA-256 local comparado con catálogo en las 1.164, sin faltantes ni divergencias. Sincronización copió 103 archivos en la ejecución inicial y 0 en la verificación incremental final.
- Catálogo Studio: 1.843 registros (671 GitHub, 1.164 Drive, 1 archivo local conservado y 7 entradas de paquete); 991 imágenes con dimensiones y GIF con conteo de cuadros. La fuente local no listada es una referencia de composición aprobada por el propietario, no arte de juego.
- Build privada: activa; Studio y Ovis responden correctamente. A20 abre desde Studio y muestra escena real del bosque con Tovan.
- Sincronización: `complete`, 0 discrepancias y 0 transferencias parciales detectadas. Se conservaron originales, duplicados, históricos y divergencias locales; no se borraron ni sobrescribieron recursos.
- Aprobación: la referencia de diálogo de Issue #176 se muestra como aprobada únicamente para composición. No se transfirió esa aprobación a arte o recurso de runtime.

## Historial

### 2026-12-17 — Recuperación de Drive, reconciliación de fuentes y despliegue privado

- **Trabajo:** RB11 AVANZA, Issues #346/#96; revisión de #347–#351 y despliegue de la recuperación visual en Studio.
- **Rama/PR:** `feature/rb11-346-runtime-recovery-final`, PR #349 listo para revisión. #348 se cerró como duplicado consolidado; su historial permanece y sus commits son ancestros exactos de #349. #350 está listo para revisión; #351 sigue en draft hasta combinarlo preservando la referencia local.
- **Problemas observados:** la referencia local aprobada no pertenecía al inventario Drive y no se podía abrir desde la API por ID; al entrar a A20 la vista anterior persistía durante la carga, dando impresión de que no había cambiado; el estado del catálogo llamaba “candidato” a la referencia de composición aprobada.
- **Correcciones:** el catálogo preserva la identidad y origen local del archivo no listado; el handler sirve recursos locales indexados; A20 presenta inmediatamente estado de carga y luego la escena; la interfaz nombra la referencia según su alcance real. No se modificó el arte ni se promovió a runtime.
- **Recuperación:** sincronización inicial finalizada a las 00:53 hora de Chile: 1.164 encontrados, 103 copiados, 1.164 verificados, 0 divergentes. Reconciliación incremental posterior: 1.164 encontrados/verificados, 0 copiados, 0 divergentes y 1 archivo local no listado preservado. Los 1.164 tamaños y MD5 coinciden con el inventario de Drive; SHA-256 local coincide con los 1.164 hashes del catálogo. No se atribuye SHA-256 remoto a Drive.
- **Inventario:** 1.843 recursos en catálogo, de los cuales 671 provienen de GitHub, 1.164 de Drive, 1 es local y 7 corresponden al paquete de revisión existente. Los 991 recursos de imagen tienen dimensiones registradas; los GIF indexados tienen conteo de cuadros. 24 registros permanecen sin disciplina confirmada. No se realizó limpieza destructiva de duplicados ni archivos históricos.
- **Cambios de código:** commits `482f2c5`, `d3e64c1`, `feaa835`, `9e8ccfc`; archivos de catálogo/sincronización, handler de Studio, presentación A20, etiquetas de estado y pruebas de regresión.
- **Verificación de código:** 16 pruebas Python dirigidas pasaron (catálogo/origen, ruta HTTP, aceptación A20 y RM09); 18 pruebas JavaScript A20 pasaron; `py_compile`, `node --check` y `git diff --check` pasaron. No se instaló Pillow ni otra dependencia global.
- **Verificación desplegada:** Studio y Ovis devolvieron HTTP 200; prueba Playwright con viewport móvil 410×502 abrió directamente la referencia local y A20 sin precargar la biblioteca, cargó el PNG real de 941×1672 y llegó a la escena del bosque. Cero errores de consola/red en la sesión. Evidencia visual privada: capturas reales de Inicio, detalle de referencia y A20 en el paquete local de pruebas de RB11.
- **Prueba de juego:** aceptación aislada de A20/RM09 cubre la aventura, incluida la resolución hasta el epílogo; la prueba de navegador de esta intervención verificó apertura y primera escena, no una partida completa en dispositivo físico. No se declara aceptación global del juego.
- **OAuth:** la ejecución anterior reportó `invalid_grant`; el permiso vigente se verificó como solo lectura. La documentación de Google contempla expiración de refresh token para aplicaciones externas en modo Testing y otras causas de `invalid_grant`, pero no se verificó el estado de publicación de esta aplicación; causa exacta **no verificada**. No se reautenticó ni expuso información de credenciales.
- **PR recientes:** #349 contiene el trabajo de #348 más la recuperación de este corte y está listo para revisión. #348 quedó cerrado como duplicado, sin borrar rama ni commits. #350 quedó listo para revisión después de 4 pruebas enfocadas. Las 2 pruebas de #351 pasan, pero sigue en draft: el merge simulado sobre #349 detecta conflicto en `build_catalog.py`, y el build aislado omite la referencia local que #349 conserva. El catálogo aislado no cambió el estado de los registros coincidentes; #351 debe combinarse preservando la reconciliación de origen antes de desplegarlo. No se actualizó el catálogo productivo con esa rama aislada.
- **Despliegue:** Studio ejecuta el commit `9e8ccfc5f766c3e4ff93d1f04b3e4c36236e08b1`; servicio activo. Ovis permanece en su ruta raíz; no se alteraron Tailscale, red, firewall, SSH ni servicios ajenos.
- **Bloqueos/pendientes:** combinar #351 con la reconciliación de origen de #349 antes de aplicar su builder; determinar en Cloud Console si OAuth está en modo Testing (sin reautenticar); completar una partida E2E por navegador móvil. PR #349 y #350 están listos para revisión; no se fusionaron automáticamente.
- **Próximas acciones:** revisar el delta de #351; actualizar el catálogo solo tras confirmar estados exactos; publicar recibos y accesos de recursos nuevos en Studio; dejar el despliegue de cada código posterior condicionado a PR fusionado o autorización explícita.
- **Comunicación:** resultado publicado en Issue #346, comentario `7795331030`; no se incluyeron credenciales ni rutas personales.
