# RB04 · Lote creativo VFX v001

Entrega material solicitada por el propietario: seis prioridades creativas restantes cubiertas por diez recursos candidatos, 155 cuadros de atlas, 53 archivos originales publicados en Drive en `design/effects/creative-vfx-v001/`. No se alteran motor, canon, reglas, personajes, poderes ni archivos previos. Complementa #174 (FXP01/02). RB04 entrega; RB10/propietario decide arte; RB11 incorpora al laboratorio, no habilita sin hechos/binding real.

## Inventario

| ID | Recurso | Cuadros | ms | Celda | Uso |
|---|---|---:|---:|---|---|
| FXP03 | Estela de esquiva | 15 | 1020 | 112×56 | Una ejecución |
| FXS01 | Tensión de seda | 16 | 1270 | 168×56 | Una ejecución |
| FXS02 | Ruptura y retroceso de seda | 16 | 1150 | 168×64 | Una ejecución |
| FXS05 | Destensado de seda sin ruptura | 16 | 1310 | 168×72 | Una ejecución |
| FXS03 | Proyección de seda | 16 | 910 | 176×64 | Una ejecución |
| FXS04 | Advertencia de ataque | 12 | 1200 | 80×48 | Una ejecución |
| FXI01 | Enfoque de objeto o pista | 16 | 1430 | 64×64 | Una ejecución |
| FXI02 | Destello de objeto hallado | 16 | 1370 | 56×56 | Una ejecución |
| FXA01 | Motas ambientales suspendidas | 16 | 2400 | 160×112 | Bucle ambiente opcional |
| FXA02 | Goteo de caverna | 16 | 1600 | 64×112 | Bucle ambiente opcional |

## Condiciones de integración

- **FXP03**: RAIDER_EVADE confirmado con desplazamiento real, dirección y punto de suelo validados; invertir solamente estela si corresponde, nunca sprite. Sin teletransporte.
- **FXS01**: A20.S05: hilo existente realmente tensado y extremos registrados; no crea bloqueo ni contacto; prop persistente gestionado aparte.
- **FXS02**: A20.S05: solo si acción compatible y ruptura física confirmada; si solo se destensa, no mostrar ruptura. Corredor libre depende del resultado persistido, nunca del efecto.
- **FXS05**: Hilo existente cede o pierde tensión según resultado confirmado, sin ruptura certificada; prop y corredor dependen de hechos persistidos y geometría.
- **FXS03**: Biblioteca: requiere ataque de proyección explícitamente autorizado y ejecutado, emisor, dirección y trayectoria verificados. A20 no confirma ese ataque; no habilitar automáticamente. No captura ni daño inferidos.
- **FXS04**: PRE_DECISION: amenaza realmente anunciada, enemigo activo e intención confirmada; acompañar con texto. No ejecuta ataque, daño, plazo ni revela área de impacto.
- **FXI01**: Objetivo existente visible y examinado/descubierto según hecho confirmado; nunca crea pista, conocimiento, objeto ni don D06. Para enfoque previo a la acción, solo señal de objeto ya visible.
- **FXI02**: Objeto ya existente y hallazgo confirmado; material/luz compatibles. No genera objeto, recompensa, pista, poder ni conocimiento; no usar por selección sin resultado.
- **FXA01**: Capa ambiental opcional en escena con partículas compatibles; sin hecho narrativo ni mecánica, no tapa texto; pausa en suspensión y baja batería.
- **FXA02**: Solo ambiente húmedo con origen y superficie de llegada visualmente compatibles. No implica agua disponible, peligro, daño ni cambio de terreno.

- La ruptura no equivale a destensado: FXS02 requiere rotura física confirmada; FXS05 permite representar el hilo que cede sin inventar una ruptura. FXS03 es biblioteca, no ataque A20 autorizado. Advertencia FXS04 es PRE_DECISION sin tiempo límite ni ejecución; acompañar de texto. FXI01/02 no sustituyen dones o conocimientos. FXA01/02 no representan recursos disponibles ni mecánicas.
- En combate, emitir solo presentación del evento real; evitar repetición ante recarga/replay. En ambiente, pausar fuera de escena/suspensión y desactivar en modo reducido. Nunca inferir contactos, trayectoria, dimensiones de gameplay, huecos, daño ni geometría a partir de posiciones demo. Mantener capa/oclusión y viewport según RB07. No se altera la máscara ni la silueta de actores.

## Evidencia material y QA

Atlas RGBA, preview aislada, composición 410×502, pico PNG y variante reducida para cada recurso; en ambiente la reducida es fondo estático sin efecto. Además hoja de contacto, fuente generativa reproducible y manifiesto (53 archivos). GIF de revisión en bucle, no comportamiento runtime. Cinco maestros de referencia con SHA cotejado, cámara C/actores estáticos exactos; galería crop proporcional ilustrativo sin geometría oficial. Grieta y galería son pruebas visuales, no afirmaciones de objeto/posición real. 155 cuadros, borde transparente, reconstrucción exacta por celda, extremos vacíos o cierre periódico, tiempos GIF exactos, pixels exteriores y actores conservados antes de cuantización. Picos revisados estáticamente; revisión temporal oficial, dispositivo y runtime NOT_VERIFIED. 53/53 SHA-256, tamaño y carpeta cotejados en metadata Drive; sin duplicados. No se declara readback binario completo.

Manifiesto [creative-vfx-manifest.json](creative-vfx-v001/creative-vfx-manifest.json), [registro normalizado](../studio/overrides/rb04-creative-vfx-v001.json). Reproducir: `python generate_creative.py --refs <directorio con cinco fuentes exactas> --out <directorio vacío>`. Fuente en Drive junto con binarios. Sin acceso público ni IDs privados en repo.

## Handoff

- RB10: revisar los diez candidatos, no confundir con poderes. Registrar decisión por SHA/revisión.
- RB11: recibir los 53 archivos desde espejo, verificar bytes, incorporar laboratorio/colección (categorías combate, seda, advertencia, interacción, ambiente), mostrar previews, estado candidato y condiciones. No modificar motor para habilitar FXS03 ni activar ningún efecto sin condición y binding. Mantener fallback sin VFX.
- RB06/RB07/RB08: confirmar evento/resultado, materiales, dirección, puntos de suelo/emisor/receptor, prop y oclusión, temporización oficial; no crear hechos ni bloquear Jugable-01 por un efecto opcional. Mantener reglas, persistencia, escala y maestros.
