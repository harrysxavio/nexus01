# RB04 — Efectos físicos A20 v001

Entrega de producción material candidata para RB10/RB11. No se amplía canon ni se añade habilidad. PR #152 se usa como referencia del recorrido completo, no como evidencia de despliegue. Fuente de contexto CONTEXTO v004: cámara C, Tovan base v014, Hilandera K0 v003, SHA de los tres recuperados y cotejados con sus manifests. Los personajes se muestran estáticos a escala oficial, sin fabricar ataques. El efecto se añade en capa independiente y se limita a [24,50,386,278). Los puntos de demostración son hipotéticos, no contactos validados ni frames del juego.

| ID | Efecto | Celda | Cuadros | Duración | Pivote | Ancla demo |
|---|---|---|---|---|---|---|
| FXP01 | Polvo de impacto | 112×72 | 12 | 900 ms | 56,58 | 218,253 |
| FXP02 | Chispas de contacto duro | 96×88 | 10 | 750 ms | 48,44 | 187,208 |

## Condiciones de uso
- FXP01: H04 / ground_contact confirmado y persistido, superficie compatible con polvo, contacto proyectado verificado. Sin daño inferido.
- FXP02: Contacto físico/desvío confirmado y persistido, materiales compatibles con chispas comprobados y ancla de contacto verificada. No por guardia genérica, daño, G01 ni contacto de carne.
- Reproducir una vez, exclusivamente después de confirmar recibo de persistencia y beat válido. Pivote proyectado menos pivote de celda por escala. El pico visual no es momento de contacto; inicio/clock y ancla real requieren RB07/RB11. Para salto o movimiento reducido, conservar el resultado persistido sin reejecución. No reusar R04 como polvo, no hacer flash global, no forzar H02/T07. No activar por tiempo de espera, selección del usuario o guardia sin contacto.
- FXP02 no debe aparecer automáticamente en A20: comprobar primero materiales, si no hay hechos compatibles omitir. FXP01 tampoco se activa sin suelo real confirmado. No establecer posiciones absolutas de gameplay a partir de las composiciones.

## Evidencia y reproducción
22 cuadros RGBA, 2 atlas, 2 GIF aislados, 2 GIF de composición 410×502, 2 PNG de pico, 2 variantes reducidas de 380 ms, script y manifiesto (12 archivos). Fuente generativa determinista con Pillow/Numpy; sin recurso gráfico externo nuevo. Validación local ejecutada: extremos transparentes, bordes, cuadros exactos al atlas, duración exacta GIF, exterior viewport sin cambios antes de cuantización GIF. Revisión estática de los picos en cámara real: ambos legibles, no hay alteración de los maestros. No se certifica continuidad perceptual de gameplay ni placa. Las 12 SHA-256 locales coinciden con metadata remota Drive; no se afirma relectura binaria de los 12. Ruta Drive relativa design/effects/physical-vfx-v001/; ver [delta normalizado](../studio/overrides/rb04-physical-vfx-v001.json). El script generate_physical.py se ejecuta con --refs (directorio con los tres maestros exactos) --out (directorio de salida vacío). Las previews están en bucle para revisar, no son runtime. No se añade ningún poder al libro ni se modifica G01/R01.

## Handoff
RB10 revisar entrega candidata; RB11 recibir y verificar bytes desde espejo, añadir al laboratorio de efectos físicos/combate, sin confundir con poderes. RB06 confirma hechos, RB07 confirma anclas y sincronización; RB11 integra solo si las puertas pasan, con fallback sin efecto y no repetición de eventos. No se modifica runtime ni studio-state desde RB04. Priorizar efecto de polvo para H04 cuando la build lo permita; chispas solo con contacto y material adecuados. No bloquear la aventura por un efecto opcional.
