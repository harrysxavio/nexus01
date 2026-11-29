# Hosting Rune-Boy — propuesta operativa de preproducción

Estado: no contratado ni desplegado. El propietario indica preferencia por Hostinger si se usa VPS. No constituye aprobación de compra ni de implementación.

## Diferencia entre servicios
GitHub conserva código; Drive puede conservar respaldos exportados y documentación; VPS es un Linux remoto que ejecuta procesos y almacena estado. Firmware vive en cada dispositivo. VPS coordina campañas compartidas, miembros, mensajes, eventos, base de datos y distribución de contenido; IA opcional externa. Campaña clásica individual y herramientas funcionan sin VPS.

## Candidato
Hostinger KVM 1: 1 vCPU, 4 GB RAM, 50 GB NVMe, 4 TB de transferencia según https://www.hostinger.com/vps/ubuntu-hosting consultado 2026-11-29. Estimación suficiente para API y base de datos de pocos jugadores, no dimensionamiento validado ni LLM/voz pesada local. Comprobar precio chileno, impuestos, pago adelantado, renovación y región (Brasil candidato, medir latencia). No contratar hasta piloto y prueba local aprobados. Si se reutiliza VPS existente, comprobar recursos y aislamiento.
Plantilla Ubuntu 24.04 con Docker: https://www.hostinger.com/support/8306612-how-to-use-the-docker-vps-template-at-hostinger/ . Docker Manager: https://www.hostinger.com/support/12040789-hostinger-docker-manager-for-vps-simplify-your-container-deployments/ . Panel y firewall: https://www.hostinger.com/support/5726606-how-to-use-the-vps-dashboard-in-hostinger/ .

## Ruta de despliegue futura
1. Probar localmente API FastAPI, SQLite WAL (candidato, una instancia de escritura) y 3 clientes simulados; test de concurrencia, idempotencia, red caída y backups. No IA necesaria.
2. Contratar VPS solo tras puerta de aprobación. Seleccionar plantilla Ubuntu 24.04 + Docker; no reinstalar servidor existente sin backup y consentimiento.
3. Configurar SSH con clave y usuario administrativo no root, actualizar, firewall Hostinger y sistema, limitar SSH; validar acceso alternativo antes de deshabilitar contraseña/root. Solo exponer 80/443 para HTTPS, SSH restringido; no publicar API interna o base de datos.
4. Configurar dominio/subdominio propio y registro DNS A a IPv4 VPS; Caddy candidato como proxy HTTPS con certificado automático, DNS y puertos correctos. No inventar dominio real.
5. Crear Docker Compose versionado (API, volumen persistente, Caddy); secretos fuera de Git; .env.example solo placeholders. No ejecutar contenedores privilegiados; limitar logs y reinicios. Mantener SQLite en volumen local persistente, no red compartida; si concurrencia exige migrar a PostgreSQL privado. No incluir IA en VPS inicial.
6. Desplegar revisión Git específica desde el repo; comprobar healthcheck, autenticación, certificado TLS válido en ESP32, sincronización, reconexión desde redes distintas, 3 miembros y cuarto sintético. No desactivar verificación TLS.
7. Backup consistente y cifrado de base de datos fuera del VPS, restauración probada; snapshots del proveedor complementarios, no único respaldo. Monitorizar CPU, RAM, disco, latencia, errores; actualizar versiones y rollback.
8. Configurar endpoints de dispositivos sin secretos compartidos; cada dispositivo con credencial individual y revocación. Si servidor cae, modo clásico y cola offline. IA/voz remota futura, independiente, con proveedor autorizado y coste explícito.

No generar comandos de instalación ni Docker Compose productivo hasta aprobación de desarrollo. No almacenar IP, dominio privado, claves o datos de familia en repo público. No asumir Tailscale nativo en ESP32.
