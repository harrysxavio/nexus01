# RM09 — demo offline de contrato A20.S04

Este prototipo aislado demuestra persistencia/idempotencia del contrato RM02 en una fixture local. No es runtime ni backend productivo: no incluye reglas de combate, resolver, campaña, red, animación, firmware o escritura de progreso. `fixture_id` debe estar bajo el namespace `fixture:`. No recibe credenciales ni abre puertos.

## Ejecución reproducible

Requiere Python 3.11+ y solo biblioteca estándar. Desde esta carpeta:

```sh
python3 -m unittest discover -s tests -v
python3 cli.py --db /ruta/privada/rm09.sqlite3 --run A
python3 cli.py --db /ruta/privada/rm09.sqlite3 --resume fixture:event:A
```

La CLI `announce` mantiene H02 indefinidamente: sin timer, autoplay, ataque ni mutación, y G01 oculto. Las opciones A/B/O seleccionan vectores fixture deterministas del contrato; no son reglas de combate. SQLite guarda el evento de fixture una sola vez y verifica un recibo de contenido mediante read-back antes de presentar. `--resume` solo relee el evento ya guardado. Repetir la misma identidad es idempotente; cambiar payload o revisión bajo la misma identidad se rechaza sin sobrescribir el original. Ante error de almacenamiento, `cli.py` responde con `TECH_CHECKPOINT` sin presentar consecuencias.

La base de datos queda bajo la ruta indicada por quien ejecuta el demo. Usa WAL y `synchronous=FULL`; para respaldar, detener escrituras y copiar el archivo con `sqlite3.Connection.backup()` o `VACUUM INTO` desde una instancia privada. Eliminar/reiniciar la fixture es una decisión local explícita; no hay comando de purga en el prototipo.

## Alcance de pruebas y límites

Las pruebas cubren HOLD/G01, resultados A/B/O, persistencia/read-back, replay sin segunda inserción, rechazo de colisión de IDs, fallo de escritura, reapertura de SQLite y fallback sin animación. Las pruebas de escritorio no validan motor, arte, percepción, hardware, comportamiento físico ni cierre de A20. Anclas y layout permanecen candidatos; toda escena es diagnostic-only.
