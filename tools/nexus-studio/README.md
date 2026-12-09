# NEXUS Studio

Portal privado de producción y revisión. La primera carga solo acepta el paquete privado **RuneMotion M0.1 · Ola 5**; no indexa por heurística ni inventa entregas para módulos vacíos.

## Ejecutar pruebas

Desde la raíz del repositorio, con Python 3.12 del sistema y FFmpeg ya disponibles:

```sh
NEXUS_STUDIO_SOURCE_ZIP="${PRIVATE_O5_ZIP}" python3 -m unittest discover -s tests/nexus_studio -v
python3 -m py_compile tools/nexus-studio/app.py tools/nexus-studio/import_package.py tools/nexus-studio/rm09_bridge.py
git diff --check
```

Para saltar la prueba de importación del ZIP real, omite `NEXUS_STUDIO_SOURCE_ZIP`; las pruebas de API y el simulador fixture siguen ejecutándose con datos sintéticos que nunca se muestran como arte.

## Importación privada

La aplicación no descarga Drive ni modifica GitHub. El importador acepta el esquema `rb11-ola5-private-visual-review-v001`, comprueba los hashes del ZIP, HTML, manifiesto, capturas y siete recursos, y rechaza rutas inseguras o reemplazos divergentes. La primera importación conserva el ZIP y las imágenes en el directorio privado de salida indicado por `--data-dir`. FFmpeg se usa solo para extraer cuadros locales de los GIF; si no está disponible, la imagen GIF se muestra con reproducción nativa y sin controles de cuadro.

```sh
python3 tools/nexus-studio/import_package.py \
  --zip "${PRIVATE_O5_ZIP}" \
  --data-dir "${NEXUS_STUDIO_DATA_DIR}"
```

`NEXUS_STUDIO_DATA_DIR` debe ser una ruta privada fuera del repositorio. La importación repetida del mismo hash es inocua; otra entrega bajo el mismo nombre no se sobrescribe.

## Servicio de usuario

`deploy/nexus-studio.service.template` define un servicio systemd **del usuario `harrys`**, loopback `127.0.0.1:7318`, sin privilegios, con límites de 30% CPU, 256 MiB RAM y 16 tareas. La unidad corre sin root y escribe únicamente SQLite/fixtures mediante sus endpoints; las rutas de recursos son de solo lectura. El gestor de usuario de este host rechazó el sandbox de mount/capabilities, así que la unidad no declara aislamiento del filesystem. No usa el puerto 7317 de Ovis.

Después de importar el paquete:

```sh
python3 tools/nexus-studio/deploy/install_user_service.py
systemctl --user daemon-reload
systemctl --user enable --now nexus-studio.service
systemctl --user status nexus-studio.service
```

El instalador obtiene la identidad de usuario de Tailscale desde el estado local y la guarda en `studio.env` con modo `0600`; no imprime la identidad. Si existían la unidad o el archivo de entorno, guarda una copia antes de reemplazarlos. El acceso HTTP exige el encabezado de identidad que Tailscale Serve añade, compara el login con la allowlist y requiere mismo origen para las escrituras. El servicio no escucha en interfaces LAN ni tailnet.

El destino previsto es `<ruta privada tailnet>/studio/`. **La aplicación no configura Tailscale Serve**: la ruta `/` existente pertenece a Ovis (puerto 7317), y la incorporación `/studio/` debe hacerse como cambio aditivo separado y aprobado, preservando exactamente la ruta actual. No usar Funnel ni abrir puertos.

## Simulador RuneMotion

La vista usa la composición real de 410×502, T01 candidato y K0 estática candidata del paquete. Es posible iniciar fixture A o B, mantener la amenaza HOLD, seleccionar esquivar/defender/observar, confirmar, omitir la presentación y reanudar sesiones SQLite. El adaptador `rm09_bridge.py` invoca el `prototype/runemotion-m01/rm09_cli.py` existente con argumentos, sin shell. El Store, resolver, director y persistencia permanecen en RM09; JavaScript solo envía acciones y presenta las respuestas.

Cada sesión usa namespace `fixture:` y una base local independiente. No escribe estado real de campaña. La pantalla y capturas indican que es una demostración fixture, no reglas aprobadas ni juego ejecutable. G01 permanece oculto; K0 no significa H01 terminada; H02 sigue bloqueada.

## Revisión, seguridad y operación

- PNG, JPEG y GIF se sirven por hash desde el directorio privado. Los cuadros derivados se guardan aparte; los originales quedan intactos.
- El panel registra comentarios y cambios de estado en SQLite con identidad y fecha. No edita recursos originales, Drive, manifests del juego, PR ni ramas. Un estado del portal no equivale por sí solo a una aprobación técnica o artística.
- Los módulos sin recursos muestran “Aún no hay recursos indexados”. Filtros y comparaciones solo usan los recursos disponibles; no se asume que dos imágenes sean versiones equivalentes.
- No hay conexión con modelos, APIs externas ni escritura remota. Los datos privados no entran en Git.
- Salud local: `curl -fsS http://127.0.0.1:7318/healthz`. Logs de servicio: `journalctl --user -u nexus-studio.service`; el portal no registra cuerpos de comentario, identidad ni query strings.
- Para detener/reiniciar: `systemctl --user stop|restart nexus-studio.service`. Para actualizar el código, usar un PR y desplegar el commit revisado en el worktree de servicio; no fusionar automáticamente.

La vista web puede abrirse desde computadores, teléfonos Android y tablets con navegador moderno cuando la ruta Tailscale Serve esté autorizada. Requiere que ese dispositivo esté conectado a Tailscale y sea de la identidad allowlisted. No modifica Ovis ni requiere Termux.


## Siguiente alcance autorizado
Ver [estándar RB10 v001](../../docs/RB10_NEXUS_STUDIO_STANDARD_V001.md) y [esquema de intercambio](../../design/studio/delivery-schema-v001.json). Acceso privado confirmado por propietario; no cambiar Serve. Generalizar importador e índice existentes de forma compatible, no otro portal. Este encargo no indica que catálogo múltiple o nueva aprobación ya estén implementados; RB11 ejecuta y prueba mediante PR.
