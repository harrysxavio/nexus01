# Arquitectura objetivo v0.3 — sin implementación

Firmware candidato ESP-IDF/C++ + LVGL, versiones/BSP por verificar en ejemplo oficial del modelo exacto. Capas: BSP, core (navegación, eventos, estado, tema), apps (aventura, círculo, reloj, pomodoro, ideas), servicios (persistencia, audio, red, sync, IA), renderizador por capas y animación de catálogo. Módulos registran ID, etiqueta, icono, apertura/cierre y ciclo de vida.

Motor determinista compartible: estado + elección + semilla persistente + versión de reglas → resultado validado. Separar reglas de narración. IDs de efectos permitidos; el narrador no modifica recursos. La primera asignación de don se guarda atómicamente y no se repite tras reinicio. Historial de eventos y checkpoints versionados, migraciones, pruebas de recuperación. Prototipo JSON de piloto solo ilustrativo; no contrato API aprobado.

Backend candidato Python/FastAPI y base persistente; HTTPS o MQTT TLS a decidir. Modelo de membresía extensible (ver CIRCLE), autorización por círculo/campaña, códigos temporales, revocación, credenciales fuera de Git. Eventos idempotentes y transaccionales, control de versión, cola persistente. No acoplar usuario a dispositivo. Campañas locales separadas de compartidas salvo migración diseñada.

Modo clásico sin IA, motor local para historia individual. Modo IA proveedor autorizado y configurable, respuesta estructurada validada, fallback clásico cuando compatible; no asumir API gratis por suscripción de chat. Voz opcional, consentimiento antes de subir audio. No enviar notas al narrador. No bloquear herramientas por red o IA. No transmitir imágenes o vídeo para animaciones; catálogo local y cues de escena.

Presupuestos, pines, interfaces, tasas de refresco, consumo y versiones aún no validados. Evaluar funcionamiento a 3 miembros reales y 4 sintéticos; capacidad final a determinar. No iniciar desarrollo hasta aprobación de preproducción.

## Adenda v0.4
Ver [HARDWARE_CONNECTIVITY](HARDWARE_CONNECTIVITY.md) para firmware nativo, almacenamiento, Wi-Fi obligatorio en experiencia cooperativa, BLE opcional, hosting candidato y presupuesto. Ver [PERSONALITY_ENGINE](PERSONALITY_ENGINE.md) para fórmula candidata, persistencia y evidencia. El ESP32 no aloja backend ni LLM; el servidor es autoridad solo de campañas compartidas. No iniciar implementación.

Adenda v0.5: catálogo versionado de raza, casta, perfil base y variantes culturales; identidad estable caste_id y base_profile_id, nueve protagonistas elegibles vía catálogo versionado, sin hardcodear sus reglas. Ver RAIDERS y PERSONALITY_ENGINE. No implementar aún.

Adenda v0.6: identity base_id por combinación raza/casta, race_rig_id para recursos de animación; catálogo candidato v0.6. Compartir motor y escenas, usar variantes de narración y cues. No multiplicar motores por personaje.

## Adenda v0.7
Instancia UUID separada de arquetipo. Identidad generada determinista con semilla persistente, tres preguntas y variantes; IA solo propone don en contrato validado por motor. Autoridad de círculo y colisiones en servidor. SD almacena assets versionados y audio, PSRAM cache, flash firmware/checkpoint. Ver tres documentos V07. No implementar.

Adenda v0.11: simular rasgos con int64 y centésimas, versionar reglas y vectores; mismo resultado local/servidor. Persistir evento antes de animar; motor valida efectos y recuperación. No implementar todavía.

Adenda v0.12: entidades GuideProfile/RaiderInstance; motor de necesidades y rutas en grafo, motor por pulsos, catálogo versionado de poderes y técnicas, soporte externo transaccional. No reloj de deterioro fuera de juego, LLM solo forja/narración validada. Herramientas y escena ambiental aisladas. Ver documentos V012.
