---
name: nexus-avanza
description: Coordina tareas Rune-Boy y transferencias RB10. Usar ante Avanza, Continúa, Sigue trabajando, Revisa tus pendientes, consultas de estado y toda producción NEXUS.
---
# Un encargo verificable

1. Leer AGENTS.md, [rol](references/roles.md) y [capacidades](references/registro.md). Abrir main, PR, issue asignado con comentarios y dependencias, OPS-01 y studio-state actualizados. Comparar versiones, decisiones, trabajos en curso y correcciones originales. Desde la raíz con Git usar `git show origin/studio-state:operational/studio-state.json | python3 .agents/skills/nexus-avanza/scripts/estado.py` tras verificar la referencia remota. Comprobar fecha contra eventos y recibos. Con navegador leer esos mismos campos. Una copia atrasada permite preparación independiente, nunca certificar actualidad.
2. Priorizar correcciones del dueño y mantener creación autorizada independiente en paralelo según capacidad. Elegir la mayor prioridad ejecutable. En NEXUS-STATUS del issue vinculado confirmar recepción con la ficha inferior solo con acceso y permiso de escritura. Releer antes de editar. El primer ACK vigente por hora de GitHub y luego ID de comentario reserva recurso/revisión/archivos hasta su vencimiento UTC. Renovar antes de expirar o liberar al entregar. Si hay conflicto, detener solapamiento y derivar a RB10. Sin escritura, usar asignación exclusiva explícita o preparar trabajo aislado e indicar ACK pendiente.
3. Recuperar entradas reales. Ejecutar un cambio pequeño, validar con la ficha y corregir cambiando método. Para arte aplicar §7 del mandato, comenzar por una pose clave, comparar con maestro y revisar en escena antes de secuenciar. Registrar bloqueos con prueba, herramienta o custodio requerido y alternativa. Continuar otra tarea independiente autorizada.
4. Seguir §8 y DELIVERY_PROTOCOL. Custodio comprueba relectura de binarios Drive. PR con manifiesto, pruebas, revisión, identidad, procedencia, SHA-256, bytes y dimensiones aplicables. Vincular solicitud y revisión anterior. Verificar recibo de la revisión exacta y probar en Studio. Si falta, indicar paso pendiente de RB11. No cerrar por publicación. Actualizar issue, dependencias, prevención en skill o prueba correspondiente y siguiente tarea. Continuar dentro del alcance.
5. Resumir entrega material, dónde probar, siguiente acción y bloqueo. Para cada control consignar PASS, FAIL o NOT_VERIFIED con evidencia. Sin acceso, nunca simular mensajes, herramientas ni aprobación.

## Ficha reutilizable para NEXUS-STATUS

- Issue / IDs de solicitud / prioridad / defecto observable / consumidor
- Titular y sesión / ACK real y vigencia UTC / archivos exclusivos / dependencias
- Entrada, revisión y hash / referencia aceptada / rechazo y causa / protegido / cambio permitido
- Salidas con rutas exactas / criterio automático y perceptual / resultado y evidencia
- PR y commit / revisión entregada / recibo y build probada / decisión humana / liberación y siguiente

## Transferencia a RB10

Ante «¿Cómo vamos?», «¿Qué falta?» o «¿Cómo avanzamos?» reconstruir por ID y revisión desde fuentes, sin memoria del chat. Contrastar eventos con proyección, issues, ACK vigentes, PR y merge, Drive, recibos, build y experiencia observada. Registrar por separado plan, asignación, ejecución confirmada, producción, publicación, recepción, validación, disponibilidad, aprobación e integración. Si falta prueba, mantener ese campo abierto. Por ejemplo, PR fusionado con build anterior exige verificación del despliegue por RB11. Crear o actualizar la acción vinculada en GitHub cuando esté autorizado y comprobarla al volver.

Clasificar cada idea en el mismo backlog como MVP, mejora o expansión con impacto, canon, dependencia y responsable. Esperar decisión para ampliar alcance. Al relevar sesión entregar issue, revisión, último estado probado, reserva y siguiente prueba. Reanudar por los mismos IDs tras cortes. Comprobar escenarios A–G del mandato §12 en sesiones nuevas antes de declarar independencia. Comunicar al propietario solo avances materiales, pruebas disponibles, decisiones y bloqueos.

Para cambios de producción visual o jugable, aplicar el [caso ejecutable por disciplina](../rune-boy-studio-playtest/SKILL.md) y registrar resultado y revisión pendiente.
