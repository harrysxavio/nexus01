# Círculo Rúnico — cooperación v0.3

Nombre funcional provisional. Un Círculo agrupa Guías y sus Raiders; no implica parentesco. El sistema debe funcionar para una persona en campaña local y para 2, 3 o más miembros según capacidad validada. Prueba MVP con 3 miembros; no fijar máximo comercial sin medición.

## Modelo
Circle(id, name, version), Membership(circle_id, guide_id, role, status), Raider(id, guide_id, race_id, state), Campaign(id, circle_id, version), Participation(campaign_id, raider_id, status), Event(id, campaign_id, actor_id, idempotency_key, expected_version), Invite(id, expires_at, status). No columnas hermano1/hermano2 ni listas fijas. Identidad del Guía independiente de dispositivo. Un personaje del usuario por campaña, no intercambiar personaje ni asumir que todos juegan simultáneamente.

## Invitación y entrada
Crear círculo → código temporal de un uso → nuevo Guía acepta → elige su raza y casta, responde tres preguntas y recibe don forjado por IA y elige arma → se incorpora en un punto narrativo compatible (campamento/fin de escena). Cada participante conserva su historia. Permitir invitación/revocación autorizadas, salida y reentrada con política explícita pendiente. Mismo linaje permitido: instancias únicas por UUID, semilla, nombre/epíteto, personalidad, historia y don; no restricción de selección. Ver IDENTITY_V07.

## Asincronía
Cada evento muestra quién puede actuar, estado pendiente/enviado/resuelto y versión. No bloquear indefinidamente por ausencia: proponer ruta individual o espera sin castigo; evitar mover al Raider ajeno sin permiso. Las acciones conjuntas requieren consentimiento de participantes afectados. Resolver escrituras de forma idempotente y transaccional. Sin conexión, observar copia local y encolar acciones compatibles; no mostrar confirmación falsa. Conflicto = refrescar estado y pedir nueva decisión, no sobrescribir.

## Privacidad
Autorización por pertenencia y campaña en servidor; no exponer notas, audio ni datos de otras campañas. Señales y mensajes entre Guías fuera de la ficción del Raider. No presencia 'en línea' inventada. Pruebas con 1, 2, 3 y un cuarto usuario sintético; incluir revocación, reintentos, caída de red y miembros ausentes.

Adenda v0.5: casta pertenece a identidad del Raider; guardar caste_id y base_profile_id. No imponer una raza/casta por integrante. Método resuelto v0.6: elección de raza y casta; coincidencia de arquetipos permitida v0.7. No bloquear a otro Guía por elección sin política aprobada.

Adenda v0.12: apoyo de Guía externo con consentimiento previo o por oferta, encuentro/fase y presupuesto autorizados, máximo 1 externo por pulso candidato. Confirmación transaccional antes de descontar coste; tarde/duplicado/conflicto sin coste, no retroceder fase. Continuar sin esperar, ningún control de Raider ajeno. Ver ENCOUNTERS_V012.
