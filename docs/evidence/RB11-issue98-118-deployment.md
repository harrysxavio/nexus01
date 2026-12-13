# NEXUS Studio · entrega RB11 #98 / #118

Desplegado: **12-12-2026** · revisión servida `c20c95b` · build `1ee8f0119b42babc3e3a93bb5b1bcaf9952f8323e554672a6f24ddd7af675d3e`.

URL privada: [NEXUS Studio](https://don-server.tail33bdb5.ts.net/studio/). El servicio existente queda activo; Ovis raíz responde 200. No se modificaron Tailscale, puertos ni otros servicios.

## Lo que está disponible

- Inicio presenta Jugar, Revisar, Colección y Novedades en ese orden. En navegador limpio, 390×844 y 360×800 mostraron las tres primeras secciones en el primer viewport. Desde Inicio se abrieron Centro de revisión, un recurso por su ID directo y Posada A01. No hubo errores de consola ni respuestas HTTP fallidas.
- La causa de la cola de aprobación vacía quedó identificada en el catálogo servido: hay 20 entregas, 6 requieren revisión del propietario y las 6 tienen vista previa disponible, pero todas tienen Visual Lock `NOT_VERIFIED`; por ese gate hay 0 elegibles para aprobar. Centro las deja abrir y solicitar cambios, y explica que falta la validación de identidad del especialista. No relajamos el gate ni ocultamos las candidatas.
- Inicio refleja el ledger productivo al momento de la prueba: 5 grupos en corrección, 1 bloqueado y 4 pendientes de asignación; no había correcciones listas. Las novedades muestran recursos y estado de corrección, sin convertir una entrega en aprobación. Las 19 filas de decisiones antes/después del despliegue son idénticas.
- A01 conserva los dos desenlaces del contrato. Chromium recorrió mediación y custodia, recargó y recuperó cada sesión, verificó crónica/recuerdo y `campaign_write=false`.
- Posada ofrece la capa de fuego candidata en “Pruebas visuales y estado”. El navegador comprobó píxeles dentro de la máscara RB02 [31,175,76,219], sin alterar hechos de la sesión. Es una prueba de presentación; la aprobación perceptual y su activación normal siguen pendientes.
- Combate rápido entra por el recorrido RM09 a la Cámara C y permite repetir A, B, O y G01 desde el estado común. A resuelve evasión (daño de laboratorio 0), B defensa (3), O sigue la resolución autónoma (defensa, 3) y G01 aplica la reserva (0 restante, daño 1) y dibuja la barrera. Cada resultado tuvo commit/readback válidos, reserva persistida, repetición idempotente y conflicto al cambiar el payload; no escribe campaña.
- Las secuencias corporales A/B se ejecutan con los atlases candidatos existentes. Siguen pendientes de revisión perceptual RB08/propietario; no se declaran aprobadas. H02 no se reactivó.

## Verificación

- `46` pruebas unitarias/integración Studio: PASS; `1` prueba opcional omitida porque depende del ZIP privado.
- Playwright Chromium aislado: A01 ambos desenlaces y reanudación PASS; fuego candidato/máscara PASS; A20 A/B/O/G01, persistencia, replay, conflicto y canvas G01 PASS.
- Playwright Chromium contra la build desplegada, sesión limpia: Inicio/revisión/detalle por ID/Posada y tamaños móviles PASS; cero errores de consola o peticiones fallidas.
- Desde Centro, Playwright abrió el retrato de Tovan sin pasar por Biblioteca: previsualización real cargada, bloqueo de identidad visible, una acción “Solicitar cambios” y ninguna acción “Aprobar”.
- Centro de revisión vía HTTPS privado: nueve fichas indican identidad pendiente; seis ofrecen “Solicitar cambios” y ninguna ofrece “Aprobar”. El motivo y la trazabilidad técnica permanecen cerrados por defecto.
- El backup SQLite previo al cambio pasó `integrity_check`; el ledger productivo no se usó para las pruebas jugables.
- La aceptación perceptual de arte, el runtime aprobado del fuego, las acciones A/B y la aceptación final del MVP siguen `NOT_VERIFIED` hasta revisión humana.

## Capturas reales

- [Inicio móvil · 390×844](rb11-home-390x844.png)
- [Inicio móvil · 360×800](rb11-home-360x800.png)
- [Centro · candidato con bloqueo de identidad y solicitud de cambio](review-center-identity-pending-390x844.png)
- [Posada A01 · diálogo y decisión](a01-dialogue-decision-390x844.png)
- [Posada · capa de fuego candidata](a01-posada-fire-candidate-390x844.png)
- [A20 · amenaza](a20-combat-threat-390x844.png)
- [A20 · acción de evasión candidata](a20-combat-evade-candidate-390x844.png)
- [A20 · acción de defensa candidata](a20-combat-defend-candidate-390x844.png)
- [A20 · barrera G01 en escena](a20-combat-g01-result-390x844.png)

Reportes reproducibles: [A01](RB11-A01-ambient-test.json), [A20](RB11-MVP-quick-combat-test.json). El cambio de código y pruebas está en [PR #122](https://github.com/harrysxavio/nexus01/pull/122).

SHA-256 de capturas y reportes:

| Evidencia | SHA-256 |
| --- | --- |
| `rb11-home-390x844.png` | `fd5acd3dc48e2f227028635076d0b5b5f92043798279735aaeb0f4975a69faa1` |
| `rb11-home-360x800.png` | `ab7054b0f75ac9f291d4ded58263e7a056063a9b60a3060f10461dd63e61f178` |
| `review-center-identity-pending-390x844.png` | `a0ed55019304de8880ca3964fff857927e4c819539d2964ef98dea5cd5372777` |
| `a01-dialogue-decision-390x844.png` | `def601b7f174ea35082eb2c5a6de052493fc9e4e76fac8a5e5ee2fdaf17d6e89` |
| `a01-posada-fire-candidate-390x844.png` | `f3b1b31d15495ef2a0d41e8d54403839045852c0c9dcbf5ccb677f51341cc35d` |
| `a20-combat-threat-390x844.png` | `2ba0c4e3c3b3ee15b598b76bb41d731e96d2070e76cd09e51c2b0b1080282c9e` |
| `a20-combat-evade-candidate-390x844.png` | `30293b753cc8c81367aacfccbe8da7580382e126b19a784ab4369c3eacdb56ae` |
| `a20-combat-defend-candidate-390x844.png` | `88837dd144accb3dfecb682904f6918838424fef02a28c44b9353ee09f131eb7` |
| `a20-combat-g01-result-390x844.png` | `bb464d00f6dace9b21c9cd53b5f9cb88a599971598915092073e699974b82d3a` |
| `RB11-A01-ambient-test.json` | `43d08df8f08bf2b69fc39f37345be95d670d83d6b436a9d90298b496b1d3b97a` |
| `RB11-MVP-quick-combat-test.json` | `ce7e2625e818d12c3c6e7c63beabbbb12b45d735f9a0753534fcf5c58f58cba5` |
