# RM09 / MVP-01 — laboratorio offline de A20.S04

El prototipo conserva las fixtures RM09 históricas y añade el namespace `MVP01` para la demostración jugable privada de NEXUS Studio. Usa el mismo `EventStore`, resolver y proyector RM02; no crea un segundo motor, API de campaña ni escritura de progreso real. No recibe credenciales, no abre puertos y no necesita un servidor gráfico.

La partida se abre desde **NEXUS Studio → Jugar MVP**. Harrys puede comenzar o reanudar allí; la ruta local persiste E → U → G → C, muestra el fragmento existente A20.S01, anima walk v014 durante los tramos permitidos y presenta la composición real CONTEXTO v004 en C. Para jugar no hace falta escoger fixtures ni inspeccionar JSON. El manifiesto curado y sus hashes están en `manifest-mvp-01-v001.json`; los binarios originales siguen en almacenamiento privado y no se copian a Git.

En `MVP-01`, A/B/O son una sugerencia al resolver: puntuación base evade=1/defender=1, A añade +2 a evade, B añade +2 a defender, O añade cero y el empate resuelve evade. Es una política candidata de laboratorio, no regla definitiva. Debido a anclas no validadas, el resultado registra la acción calculada pero no afirma desplazamiento, contacto, daño, cobertura o coste. Toda resolución confirmada termina en `TECH_CHECKPOINT`; no se altera campaña.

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

La única entrada del motor sigue siendo `rm09_cli.py`. `announce` mantiene HOLD indefinidamente: sin timer, autoplay, ataque ni mutación; G01 se mantiene oculto. SQLite escribe encuentro y evento en una transacción única, detecta replay/conflicto antes del resolver y verifica hash/read-back antes de presentar. `resume` y `skip` son de solo lectura. En la interfaz, los errores y respuestas ambiguas se muestran como no confirmados y se reconcilian con el mismo ID.

La base de datos queda bajo la ruta indicada por quien ejecuta el demo. Usa WAL y `synchronous=FULL`; para respaldar, detener escrituras y copiar el archivo con `sqlite3.Connection.backup()` o `VACUUM INTO` desde una instancia privada. Eliminar/reiniciar la fixture es una decisión local explícita; no hay comando de purga en el prototipo.

## Alcance de pruebas y límites

Las pruebas unitarias cubren HOLD/G01, fixtures A/B, persistencia/read-back, replay sin segunda inserción, rechazo de colisión de IDs, fallo de escritura, reapertura de SQLite y proyección fail-closed. El harness independiente RB06 añade caja negra para transacciones, reinicio, contratos y Q01–Q46. Las pruebas de escritorio no validan motor, arte, percepción, hardware, comportamiento físico ni cierre de A20. Anclas y layout permanecen candidatos; toda escena es diagnostic-only.

## Adaptador visual de escritorio

`visual_adapter.py` es el adaptador de escritorio histórico de RM09 y dibuja controles de CONTEXTO v004 sobre un PNG real de revisión. La interfaz jugable vigente está integrada en NEXUS Studio y usa el puente web `rm09_bridge.py`, que envía `init`, `advance`, `announce`, `submit`, `resume` y `skip` al mismo `rm09_cli.py` mediante argumentos sin shell. No contiene Store, resolver ni director duplicados. La intervención solo se confirma al pulsar `CONFIRMAR`; el CLI persiste y verifica la lectura antes de devolver el resultado. La escena usa T01 candidato y K0 estática identificada como no-H01.

Ejecute en un computador con Python y Tkinter disponibles, usando un archivo SQLite nuevo por fixture:

```sh
python prototype/runemotion-m01/visual_adapter.py \
  --db "$PRIVATE_DEMO_DB" \
  --scene "$REVIEW_PACKAGE/assets/context-v004.png" \
  --fixture RM09_A
```

El acceso a la UI gráfica no pudo ejecutarse en DON-SERVER porque Tkinter no está instalado; no se instaló ningún paquete. La importación/compilación del adaptador y su lógica se verifican headless con `tests/test_rm09_visual_adapter.py`. El HTML del paquete Ola 5 es un visor offline con capturas A/B/O del CLI; no es gameplay interactivo. Sus botones solo alternan respuestas ya capturadas.
