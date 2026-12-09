# RM09 — demo offline de contrato A20.S04

Este prototipo aislado demuestra persistencia/idempotencia del contrato RM02 en una fixture local. No es runtime ni backend productivo: no incluye reglas de combate, resolver, campaña, red, animación, firmware o escritura de progreso. `fixture_id` debe estar bajo el namespace `fixture:`. No recibe credenciales ni abre puertos.

## Ejecución reproducible

Requiere Python 3.11+ y solo biblioteca estándar. Desde la raíz de `nexus01/`:

```sh
python3 -m unittest discover -s prototype/runemotion-m01/tests -v
python3 -m unittest discover -s tests -p test_rm09_acceptance.py -v
python3 prototype/runemotion-m01/rm09_cli.py --db /ruta/privada/rm09.sqlite3 init --fixture RM09_A
python3 prototype/runemotion-m01/rm09_cli.py --db /ruta/privada/rm09.sqlite3 announce --elapsed-ms 3600000
python3 prototype/runemotion-m01/rm09_cli.py --db /ruta/privada/rm09.sqlite3 submit --event-id e-001 --revision 1 --intervention A --asset-mode missing
python3 prototype/runemotion-m01/rm09_cli.py --db /ruta/privada/rm09.sqlite3 resume --asset-mode missing
```

La única entrada es `rm09_cli.py`. `announce` mantiene H02 indefinidamente: sin timer, autoplay, ataque ni mutación, y G01 oculto. Las opciones A/B/O son solicitudes de la fixture; la fixture decide el resultado real. SQLite escribe encuentro y evento en una transacción única, detecta replay/conflicto antes del resolver y verifica el hash/read-back antes de presentar. `resume` y `skip` son de solo lectura. Las salidas son JSON; los fallos controlados no ejecutan consecuencias y quedan en `TECH_CHECKPOINT`. El modo `proxy` solo marca una proyección diagnóstica; `played_cues` permanece vacío.

La base de datos queda bajo la ruta indicada por quien ejecuta el demo. Usa WAL y `synchronous=FULL`; para respaldar, detener escrituras y copiar el archivo con `sqlite3.Connection.backup()` o `VACUUM INTO` desde una instancia privada. Eliminar/reiniciar la fixture es una decisión local explícita; no hay comando de purga en el prototipo.

## Alcance de pruebas y límites

Las pruebas unitarias cubren HOLD/G01, fixtures A/B, persistencia/read-back, replay sin segunda inserción, rechazo de colisión de IDs, fallo de escritura, reapertura de SQLite y proyección fail-closed. El harness independiente RB06 añade caja negra para transacciones, reinicio, contratos y Q01–Q46. Las pruebas de escritorio no validan motor, arte, percepción, hardware, comportamiento físico ni cierre de A20. Anclas y layout permanecen candidatos; toda escena es diagnostic-only.

## Adaptador visual de escritorio

`visual_adapter.py` dibuja los controles de CONTEXTO v004 sobre un PNG real de revisión y envía `init`, `announce`, `submit`, `resume` y `skip` al mismo `rm09_cli.py` mediante argumentos sin shell. No contiene Store, resolver ni director duplicados. La intervención solo se confirma al pulsar `CONFIRMAR`; el CLI persiste y verifica la lectura antes de devolver el resultado. La escena usa T01 candidato y K0 estática identificada como no-H01.

Ejecute en un computador con Python y Tkinter disponibles, usando un archivo SQLite nuevo por fixture:

```sh
python prototype/runemotion-m01/visual_adapter.py \
  --db "$PRIVATE_DEMO_DB" \
  --scene "$REVIEW_PACKAGE/assets/context-v004.png" \
  --fixture RM09_A
```

El acceso a la UI gráfica no pudo ejecutarse en DON-SERVER porque Tkinter no está instalado; no se instaló ningún paquete. La importación/compilación del adaptador y su lógica se verifican headless con `tests/test_rm09_visual_adapter.py`. El HTML del paquete Ola 5 es un visor offline con capturas A/B/O del CLI; no es gameplay interactivo. Sus botones solo alternan respuestas ya capturadas.
