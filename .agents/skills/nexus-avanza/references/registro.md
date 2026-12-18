# Registro local · 2026-12-12

Instalación de proyecto en `.agents/skills/<nombre>/SKILL.md`. Las tres entradas preexistentes corresponden a la base `1ede7c11ac0c872d0bce8b9f5165c90eb9db25ca`. Material propio sujeto a permisos del repositorio, sin licencia general de redistribución identificada. No se importa código externo.

| Skill | Titular y alcance | Adaptación y capacidad |
|---|---|---|
| nexus-avanza v1 | RB10 coordinación, RB11 comprobador | Mandato §§5–6, ficha, reserva, transferencia y cruce local Python 3 sin dependencias |
| rune-boy-runemotion-director | RB10 y RB07, presentación RM09 | Procedimientos Game Studio fijados en su archivo, navegador para playtest |
| rune-boy-character-rig | RB01, RB05, RB08, identidad y movimiento | Sprite-First con editor, fuentes y visor del custodio |
| rune-boy-arcane-vfx | RB04 poderes y efectos | G01 y composición sobre evento, verificador del proyecto y visor |

## Investigación y selección

Lectura de documentación, metadatos y manifiesto del plugin. Las licencias corresponden a las fuentes indicadas. No se han auditado ejecutables ni derechos de cada recurso. Sin instalación de paquetes, routers, motores, scripts o servicios de terceros. Para modelos básicos se reduce la elección a una ficha y un criterio observable.

- [OpenAI Game Studio 0.1.2](https://github.com/openai/plugins/blob/31d70cc1dabdeb08f4e12e9b2209de4d262e7f96/plugins/game-studio/.codex-plugin/plugin.json), MIT declarado por plugin. Conservar método de capturas y verbos existente en Director, evitar segundo motor.
- [abagames](https://github.com/abagames/agentic-gamedev-skills/tree/23cc9763a2538f66eb0af1b727dcf877b44f07c6), MIT. Evaluar claridad de una acción, excluir audio y telemetría.
- [gamedev-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills/tree/38c4a0267b7fc7e454a53186992ba30d209f04ac), Apache-2.0. El enrutamiento por motor aporta poco con RM09 único. Selección por rol sin npx.
- [Pixelcore](https://github.com/xikhar/pixelcore/tree/d6ed15e496217985402e6ef0f6c37bb6d35d7b42), MIT. Revisar luz por planos en RB02. Descartar repaletización automática que altere identidad.
- [qiuaoru-coder](https://github.com/qiuaoru-coder/game-design-agent-skills/tree/29e8c759ca26c6bd4f337744b647dc728bf322b6), MIT. Convertir hipótesis en prueba pequeña RB07, sin delegar canon.
- [Agent Skills](https://agentskills.io/specification), [repositorio](https://github.com/agentskills/agentskills/tree/83021e2be457a9b6679148719c1f6074f0ad975e) Apache-2.0. Cabecera y referencias locales, sin copiar especificación.
- [W3C WCAG 2.2, tamaño de objetivo](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html). Referencia web de separación para RB07. Validar uso táctil real aparte.

## Prueba y mantenimiento

RB11 local dispone de Git, Python 3 y lectura explícita de estas rutas. En la proyección `0e0b39bdcc8a5bf630d653b6c78896a97bd25fd4` el comprobador encontró 13 solicitudes vinculadas sin ambigüedad, sincronización en curso sin hora final. No acredita frescura ni ACK. La importación PIL falló en Python del sistema. Usar entorno autorizado del proyecto para imágenes. Drive de RB11 solo lectura. En chats GitHub abrir los archivos a la revisión de trabajo, comprobar permisos leyendo el issue y una fuente concreta. En custodios verificar editor y relectura de entrega autorizada. Descubrimiento automático, escritura externa, sesiones nuevas y QA perceptual quedan NOT_VERIFIED aquí.

Por actualización, revisar diff y licencias en versión fija, comprobar las cuatro cabeceras con quick_validate.py de skill-creator cuando esté disponible, ejecutar `python3 -B -m unittest discover -s .agents/skills/nexus-avanza/scripts` y repetir §12 en cada cliente. Anotar fallo en issue y ajustar la ficha afectada. Revertir por PR recuperando exclusivamente las rutas de skill de la última revisión buena y repetir comprobaciones.

Validación local v1 · PASS de formato en las cuatro skills con quick_validate.py. PASS de dos pruebas de agrupación y discrepancias. La validación estructural no demuestra producción de arte ni funcionamiento de otros clientes.

### Incremento 2026-12-13

Quinta skill local [rune-boy-studio-playtest](../../rune-boy-studio-playtest/SKILL.md). Implementación propia RB11. Reutiliza las entradas Game Studio MIT del registro y conceptos de claves y superposición descritos en el manual Krita 5.3 sin redistribuir materiales ni instalar binarios externos. Ejecución con Python, Pillow, Chromium y Playwright existentes. Casos reales de Maela, Tovan, G01 y ambas ramas de A01. Los clientes sin terminal pueden seguir las recetas por GitHub. No confundir acceso al repositorio con acceso al espejo o a una sesión de Studio.

### Incremento 2026-12-17

Sexta skill de proyecto: [rune-boy-pixelfx](../../rune-boy-pixelfx/SKILL.md), adaptador propio para PixelFX MIT fijado a `5294518ce7c72e48b6100a744596e0acf57f2826`. Autoría offline, no motor ni dependencia runtime. Instalación y prueba en servidor pendientes de RB11; no se ha ejecutado código upstream. Usar únicamente para correcciones #346, conservar Visual Lock y decisiones exactas.


Séptima skill de proyecto propuesta: [rune-boy-pixelcore](../../rune-boy-pixelcore/SKILL.md), adaptador acotado al Pixelcore 0.2.0 MIT fijado a `d6ed15e496217985402e6ef0f6c37bb6d35d7b42`. Autoría offline para pilotear una sola escena A20 y exportar arte horneado al renderer Canvas existente. No cambia runtime, RM09 ni controles; Node/Chromium/WebGL2 y QA privado quedan a cargo de RB11. La estructura del adaptador no acredita instalación ni ejecución del upstream.
