# RB05 — Preflight de referencias aprobadas v001

Instrucción directa del propietario, 15-12-2026: entregas consistentes siempre en base a referencias aprobadas. Extiende el Visual Lock existente (§7 del mandato); no sustituye la autoridad de SQLite, el criterio perceptual ni los gates de RB08/RB07/RB11. Sin cambios a runtime, esquema ni aprobaciones.

## Prueba técnica ejecutada

Script en .agents/skills/rune-boy-character-rig/scripts/check_fixed_portrait_lock.py; SHA-256 local 0ce3ae9ffded2fdbcedea042ea54f8ba594e257136c6f3ece2ad728f0a15db05. Suite test_check_fixed_portrait_lock.py SHA-256 9c95011cff121da613f8be278f7ccc2b79a14009043b3452117d51db7e7a5683. Ejecutar desde la carpeta scripts: python -m unittest -v test_check_fixed_portrait_lock (Pillow requerido). 8/8 PASS en contenedor: edición local, RGB/alpha protegido, SHA incorrecto, rechazo posterior, dimensiones, falta de cambio y ausencia de región protegida. El caso sintético PASS sigue con artistic_approval=NOT_VERIFIED.

## Caso real Maela #94/#263

Fuente autorizada: design/npcs/a01-portrait-candidates-v001/maela-portrait-neutral-master-candidate-v001.png, asset_id rb11:portrait:maela-neutral-candidate-master, revision PR #59, decisión #4, SHA d7d238edec081b32238f5292b33a1e2851dfcb30e00d4f778738cfc3eef050e1, 887×887 RGB. Decisión exacta consultada en studio-state blob 899bb5036015b649387eaa65c88d2ebd1dfd1faa y SHA del binario local comprobado. Prueba con extracto mínimo de esa decisión; para uso operativo se exige snapshot autorizado actual, no este extracto. Caja diagnóstica [408,244,637,470), rostro interior a encuadre fijo, no máscara artística universal. Sorpresa contenida A01-04A s03a; sin alterar ropa, pelo, orejas ni escala facial.

| Entrada | Resultado |
|---|---|
| Generación descartada anterior, SHA 0f3b4ce98864cae6155a957c8867f62eb94ee5f6980ca9f272c4ed1dc49b873b, 1254×1254 | FAIL dimensions_or_mode_changed |
| Misma prueba, solo resample diagnóstico Lanczos 887×887 RGB, SHA 4d1479b5d36e864c5b8a8c908a8983d6538036bbef5db89205f85aee5bfd4a6f | FAIL protected_pixels_changed: 734806 fuera, 51754 dentro |
| Referencia y decisión exactas | PASS de entrada, no aprobación de candidato |

Ningún binario de ensayo rechazado se publica, ni se propone redimensionar para pasar. El script no garantiza que la expresión interna sea natural ni que una caja sea correcta; se predeclara y revisa contra el maestro, sin ampliarla después para ocultar deriva. El control pixel-exacto aplica solo a expresiones localizadas de encuadre fijo, no poses o cambios de perspectiva. Para esos casos conservar controles vigentes de landmarks, proporciones, contacto y revisión perceptual.

## Continuidad #90/#251

#281 fusionado (098beb29651dafec95cc8779d14f9854026e2532), fuente S02 exacta; RB07 confirma 3/3 composición, 6/6 puntas en suelo manual, excedente 2 px de reserva izquierda, unión anterior derecha pendiente. RB08 #286 confirma S01 y S02 reconocibles y distintas, pero uniones ásperas, oclusiones, hilo/ancla y clave de extensión no resueltos. No emitir otro remapeo como solución anatómica, no secuenciar ni aprobar. Proyección consultada todavía no contiene delivery S02, falta recibo actualizado exacto; no certificar despliegue. RB05 necesita editor con máscara/repintado anatómico supervisado (no regeneración global). RB11 puede facilitar capacidad local bajo custodia RB05; conservar gates. Ivar #16/#18 siguen asignadas RB11. #90 y #94 abiertos.

## Límites

Preflight local opt-in por comando y exigencia documental de skill; no está cableado al importador, CI ni runtime. RB11 podrá evaluar automatización de ingreso sin reemplazar aceptación humana ni bloquear poses legítimas. No publicar como aprobada ninguna prueba descartada. No nuevos artes ni animaciones en este incremento.
