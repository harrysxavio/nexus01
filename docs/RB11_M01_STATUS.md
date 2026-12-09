# RB11 · RuneMotion M0.1 · estado de ejecución

Actualización: 2026-12-09. Estado: **RB11-01 PASS; RB11-03 / RM09 PASS para prototipo de escritorio**. No implica aprobación funcional de producción, arte, seguridad de geometría, placa ni cierre de A20.

## RB11-01 — preflight

- Repositorio oficial: `harrysxavio/nexus01`; clon actualizado desde `origin`, `main` en `165f542` (merge PR #27). Rama de trabajo: `feature/rb11-rm09-prototype`; `main` no fue editada.
- Espacio del host medido antes de las pruebas: 12 GiB `MemAvailable`, 422 GiB libres en el SSD del workspace, 4 CPU lógicas; carga reportada 0.41 / 0.54 / 0.38. No se inició procesamiento gráfico pesado.
- Herramientas verificadas: Python 3.12.3; SQLite 3.45.1 (stdlib); Git 2.43.0; FFmpeg 6.1.1-3ubuntu5. RM09 usa biblioteca estándar; no se instalaron dependencias. Pillow, NumPy, OpenCV y Shapely no estaban disponibles ni eran necesarios para esta entrega.
- Se leyeron `AGENTS.md`, el plan M0.1, las órdenes Ola 2/3/4, skill RuneMotion Director, skill character-rig, contrato RM02 v002, matriz de cues y CONTEXTO v003.
- OAuth/Drive: **no utilizado**. No hubo confirmación de revocación/rotación y autorización nueva. No se leyó ni copió Drive.

## RB11-03 / RM09 — reuso y ejecución

Se encontró un RM09 implementado y ya publicado en `main`, commit `845e618` (`feat(rb11): add RM09 offline prototype and v004 QA`). Por ello se reutilizó [el prototipo existente](../prototype/runemotion-m01/README.md); no se creó un runtime paralelo ni se sustituyó su motor. El prototipo es CLI local, usa SQLite y fixtures aislados. No inicia servicio, abre puertos, integra assets, escribe campaña ni habilita G01. El HOLD no tiene reloj; resultados solo se presentan tras commit y lectura verificada; las presentaciones faltantes usan fallback; todas las salidas de demo permanecen en `TECH_CHECKPOINT`.

### Entradas comprobadas

| Entrada | SHA-256 |
|---|---|
| `docs/adventures/RB03/RM02_A20_M01.json` | `45e91a0435d4d6b00f9bedeb9ce16f12104df942d693b53ac8d4e314810eb2fc` |
| `design/combat/rb07/runemotion-m01/cue-matrix.json` | `b20f777120fb8f0ec8f3a8c562112ee0b663eab840b512128ca3c10aaf8456ab` |
| `design/combat/rb07/runemotion-m01/context-layout-v003.json` | `aa9650993d6ca351993f55c5f74ec073bb83ad0cd307630b6e5487a700f0f46b` |

El arte candidato no se cargó en RM09: la demo de contrato corre sin binarios y G01 continúa oculto.

### Artefactos reusados

| Ruta | SHA-256 |
|---|---|
| `prototype/runemotion-m01/engine.py` | `9895d596104e931e7f74bb471b6415bdfe9c55caf1b257b3b2eb8c46c4b3a6f0` |
| `prototype/runemotion-m01/rm09_cli.py` | `ff719acd135aa7ddbb15b4699ae92e883b551db23080cec5c891e06478b02a28` |
| `prototype/runemotion-m01/fixtures/outcomes.json` | `e93906c98e95a4e8e0c5a435215eba21da16bf2b10cc719a6ef46b2ed76bf3b5` |
| `prototype/runemotion-m01/tests/test_engine.py` | `5d0b34ea365d75bbe09b8b3bdd37e8266d7782849445b4db314fbdb864bbf89a` |
| `tests/test_rm09_acceptance.py` | `d3644690037f7db13b3ee4001f13f86f5e8bd20d6890b955ec193800ba90ed79` |

### Reproducible operations and results

From the repository root:

```sh
python3 -m unittest discover -s prototype/runemotion-m01/tests -v
python3 -m unittest discover -s tests -p test_rm09_acceptance.py -v
```

- **PASS — 5/5** prototype unit tests.
- **PASS — 9/9** independent black-box acceptance tests.
- **PASS — 46/46** Q01–Q46 RM02 reference vectors, exercised by the acceptance test. No vector discrepancy was reported.
- Restart evidence: the acceptance test terminates a fresh process after SQLite commit, opens the same temporary database in another process, resumes/skips, and verifies no new event or resolver call.
- Persistence evidence: tests cover write rollback and same-ID retry, identical replay without a second resolution, conflicting payload/revision rejection, and independent SQLite read-only inspection.
- Differentiated fixtures: A resolves to the reference evade outcome; B resolves to the reference defend outcome; O dispatches the fixture's actual action. These are synthetic vectors, not combat rules.
- Fallback evidence: missing resource mode returns no played cues and retains fixture labels after readback verification.
- Result outputs are assertions over temporary SQLite databases created by the tests and removed by their test cleanup. No persistent database or private log was retained. Their stable reproducible artifact is the test suite above.
- `python3 -m py_compile` was **NOT_VERIFIED** because Python could not write bytecode into the read-only mounted repository `__pycache__`; the unit and black-box tests imported and executed both Python modules successfully.

## Resultado y límites

| ID | Resultado | Revisión requerida |
|---|---|---|
| RB11-01 | PASS | RB10 puede revisar commit base y preflight. |
| RB11-03 / RM09 | PASS técnico de escritorio; reuso del candidato publicado | RB06 revisa el contrato funcional; RB10 revisa alcance/evidencia. No equivale a runtime de producto. |
| Drive / RB11-02 | NOT_STARTED por gate OAuth | Esperar confirmación expresa de revocación/rotación y autorización de solo lectura. |
| RB11-04–08 | NOT_STARTED en este informe | Arte/gráficos esperan la autorización de Drive indicada por la orden del propietario. |

No se cambió el layout RB07, no se generaron artes, no se importó v013, no se modificó infraestructura y no se accedió al HDD. El prototipo no presenta victoria, retirada ni checkpoint seguro: termina en `TECH_CHECKPOINT`, no escribe estado de campaña y no representa ejecución en placa.

PR de este informe: pendiente de publicación. La implementación RM09 citada arriba ya está en `main`; este cambio publica únicamente la evidencia de ejecución RB11.
