# Arquitectura objetivo

## Capas
Firmware ESP-IDF/C++ + LVGL (versiones a determinar con ejemplo oficial de Waveshare).
- BSP: pantalla, touch, audio, almacenamiento, batería, energía y reloj.
- Core: navegación, tema, eventos, ciclo de vida y configuración.
- Apps: aventura, hermandad, reloj, pomodoro, ideas.
- Servicios: persistencia local, Wi-Fi, sincronización, audio, cliente IA opcional.

Servidor futuro Python/FastAPI + almacenamiento persistente. HTTPS o MQTT sobre TLS según necesidades. Identidad por dispositivo, vinculación mediante código temporal, autorización por pareja, revocación y secretos fuera del firmware y Git.

## Flujos
Local: touch → módulo → motor/reglas → guardado local → pantalla.
Cooperativo: acción local → cola persistente → API autenticada → transacción del mundo → sincronización de ambos dispositivos.
IA: estado autorizado + petición → proveedor configurable → narrativa estructurada → validación de esquema → motor determinista → presentación. El modelo no modifica directamente vida, oro, inventario ni recompensas.

## Datos
IDs únicos para jugadores, campañas, misiones, objetos y eventos. Estado compartido versionado; operaciones idempotentes con ID de evento para evitar duplicados. Conflictos de turnos resueltos por servidor. Partidas locales separadas de campañas compartidas; no fusionar automáticamente inventarios ni recompensas.
Modo sin IA permite historia preprogramada incluso con servidor; modo sin Internet permite juego local, reloj, Pomodoro y notas. No prometer cooperación remota sin conectividad.

## IA
Evaluar backend propio con modelo local o API autorizada. Una suscripción de chat no garantiza acceso a API. Sin proveedor configurado, ofrecer modo clásico sin degradar los demás módulos. Audio futuro: grabación local, STT/TTS remoto opcional. No subir audio sin consentimiento.

## Extensibilidad
Cada app registra ID, etiqueta, icono, inicialización, apertura, cierre y manejo de eventos. Compartir servicios; evitar dependencias circulares. Persistencia con migraciones y pruebas.
