# RB05 — Recuperación privada y aprobaciones exactas v001

16-12-2026. #335 fusionado; RB11 informó invalid_grant en Drive y fallo de whitespace en docs/RB05_RAICES_REVELACION_LATERAL_GATE_V001.md:9. Este incremento corrige el espacio final y reconcilia decisiones reales, sin tocar runtime, importador, SQLite ni credenciales. No hay artes nuevos; se preservan todos los gates.

## Transporte alternativo privado

Se preparó ZIP entregado al propietario en el chat RB05: RB05_recuperacion_privada_20261216.zip, SHA256 33d4a138315710746928309b8e0581080d612dbd89f0b24515af4711502f5679, 15893332 bytes comprimidos, 34 PNG/15944910 bytes de payload, 12 entregas. No se sube binario al repositorio ni se duplica el catálogo Drive. Todos los PNG decodificados y comparados SHA/bytes/dimensiones con manifiesto main blob a54c7cf8ee94b85371c8f03dfcf1a68899facf94, y releídos desde ZIP. Incluye README, recovery-manifest.json y verificar_paquete.py de solo lectura. Prueba positiva 34/34 contra fixture con tuplas exactas de ese blob; prueba negativa con hash alterado rechazada. No es prueba de ejecución en servidor. El ZIP se entrega por canal privado al propietario; RB11 requiere recibirlo por canal privado autorizado si se decide usarlo.

Procedimiento RB11: reautenticar Drive por vía autorizada; si hace falta transporte alternativo, recibir ZIP privado, cotejar SHA del paquete, revisar el script antes de ejecutarlo, ejecutar `python verificar_paquete.py RB05_recuperacion_privada_20261216.zip --manifest RUTA_AL_MANIFIESTO_VIGENTE.json` contra main autorizado, revisar revisión/estado/colisiones y preparar staging privado. No extraer sobre runtime o espejo activo, no reemplazar rutas divergentes. Importar mediante mecanismo oficial y comprobar receipt, preview y estados reales. El script verifica integridad y rutas, no lifecycle ni autorización del usuario; estos se revisan por separado. No afirmar recepción, integración o reparación de sync por este PR.

## Inventario de transporte (no catálogo nuevo)

| Entrega | Ruta | Bytes | Dimensiones | SHA256 |
|---|---|---:|---|---|
| RB05-055:landing-compression-qa:v001 | design/enemies/rm05-qa/hilandera-landing-compression-qa-v001.png | 39647 | 224×192 | 971a62f46a0ce1be32a58c535c243118644d451147bf5603896a13e5f6c94708 |
| RB05-055:landing-compression-qa:v001 | design/enemies/rm05-qa/hilandera-landing-compression-comparativa-v001.png | 59818 | 480×250 | 6cbda1458bf02b484f5ddf421b88dd472b51c9df0273bcc7a6c834b10417c7f0 |
| RB05-055:landing-compression-qa:v001 | design/enemies/rm05-qa/hilandera-landing-compression-context-410x502-v001.png | 389593 | 410×502 | a21f10ed15912d0693faf2525b3c9cb2542de85b92cf879e317480f54bca0a25 |
| RB05-055:landing-compression-qa:v001 | design/enemies/rm05-qa/hilandera-landing-k0-context-410x502-v001.png | 389158 | 410×502 | 9a2df13d88a5d05cb453f3a8bce0e06cbd2888e5eca9fb8e91600440fbc43a9b |
| RB05-055:entry-grounded-s02:v001 | design/enemies/rm05-qa/hilandera-landing-s02-candidate-v001.png | 40110 | 224×192 | 3eea6766d6d13e564850745ec5f62947b6871d4c1fc05742c5d5be3cc60b69e3 |
| RB05-055:entry-grounded-s02:v001 | design/enemies/rm05-qa/hilandera-landing-s02-comparativa-v001.png | 67896 | 696×228 | 598f215b78ac8f1b52d912a6b09d0434bf74e3f440f394651adc8bba5cfea2a3 |
| RB05-055:entry-grounded-s02:v001 | design/enemies/rm05-qa/hilandera-landing-s02-context-410x502-v001.png | 416358 | 410×502 | 78c9b741a549e74a3912dd84966b6ab0031d228e9db6e31888da9e148ff39cf7 |
| RB05-005:expression:sorpresa-contenida:v001 | design/npcs/a01-portrait-candidates-v001/maela-portrait-sorpresa-contenida-v001-master.png | 1010852 | 887×887 | 58e5512662838be66d7ecdc0771c1df4315fd47c326d251765d1813ae42044e7 |
| RB05-005:expression:sorpresa-contenida:v001 | design/npcs/a01-portrait-candidates-v001/maela-dialogue-sorpresa-contenida-alpha-128-v001.png | 29806 | 128×128 | 2e54dad9abeb28c830983c8fb6ed892951e8ba083c8fa1f1b2b10553d4e91ac4 |
| RB05-005:expression:sorpresa-contenida:v001 | design/npcs/a01-portrait-candidates-v001/maela-sorpresa-contenida-comparativa-v001.png | 363327 | 920×650 | 4355782f3462881df4f34842a0d90dc45cd981e759fd861db33d08f75c00069d |
| RB05-005:expression:sorpresa-contenida:v001 | design/npcs/a01-portrait-candidates-v001/maela-sorpresa-contenida-context-410x502-v001.png | 297487 | 410×502 | 1f996ae3227da0bc44509a3a1a49de63c14279ec4d692a57a101cdd09ddab14c |
| RB05-055:entry-silk-s01-qa:v001 | design/enemies/rm05-qa/hilandera-silk-s01-layer-v001.png | 1048 | 410×502 | 663c02f2d9bf134fccc63e2a50430eedc93951e787b948125b5bfda2ac7aff38 |
| RB05-055:entry-silk-s01-qa:v001 | design/enemies/rm05-qa/hilandera-silk-s01-context-v001.png | 416886 | 410×502 | e1a4f5389810e5e4c18174cac121bbced8d581e4797e10fb00f89a7e11ddf112 |
| RB05-049:reveal:v001 | design/enemies/centinela-cenizas-qa/centinela-reveal-v001-source-rgba.png | 171094 | 222×497 | 61307305bbf04e49c2eab15c83237f790282d71f58cb907e6c1c840dfa08f94c |
| RB05-049:reveal:v001 | design/enemies/centinela-cenizas-qa/centinela-reveal-v001-master.png | 596248 | 820×1004 | d7ee7833cb35ebd6244070947e1ab30e4ebac4feff9a866c813afd941e3167fd |
| RB05-049:reveal:v001 | design/enemies/centinela-cenizas-qa/centinela-reveal-v001-watch-410x502.png | 206895 | 410×502 | 3bec440151d5095f45c528208449263583ef68c366896550f6631caaf0b10d7d |
| RB05-060:reveal:v001 | design/enemies/capitan-cordon-rojo-qa/capitan-reveal-v001-source-rgba.png | 215799 | 229×539 | 7c1c4f19ef98c078ba71b8f33723eddb678c5b9d221ab48eb8ed9ea298fb1437 |
| RB05-060:reveal:v001 | design/enemies/capitan-cordon-rojo-qa/capitan-reveal-v001-master.png | 612460 | 820×1004 | fd895ac8a0370c964b80ef0982c3f2190b831fd48d410eb5041df9dcda81f6a3 |
| RB05-060:reveal:v001 | design/enemies/capitan-cordon-rojo-qa/capitan-reveal-v001-watch-410x502.png | 207744 | 410×502 | 71adf11f295edc5dd324bd1fff66d4da8548ab6cf320f98f2ad79175cb3b0495 |
| RB05-032:reveal:v001 | design/enemies/acechadores-ceniza-qa/acechador-reveal-v001-source-rgba.png | 82556 | 230×211 | 36b5fc08064dd96ba591c32e3fb7d1c0968695c6f5d0b2975001ccb4f20ee708 |
| RB05-032:reveal:v001 | design/enemies/acechadores-ceniza-qa/acechador-reveal-v001-master.png | 601065 | 820×1004 | 568e0a34e2e93b100612b2c2a7e50802dd5ea1544bbc7664d41a384973b2d29a |
| RB05-032:reveal:v001 | design/enemies/acechadores-ceniza-qa/acechador-reveal-v001-watch-410x502.png | 225021 | 410×502 | 4095ff4f955ccaddcf4fdc90982f2aa106fa4f93cd0b7c1cbb21b950dfaf3a16 |
| RB05-004:reveal:v001 | design/enemies/guardian-puente-reveal-v001-master.png | 3139949 | 1133×1388 | a3d73dced12273db14d152709424e291d283b4f858f0d5f8d7298a0ec8c68be6 |
| RB05-004:reveal:v001 | design/enemies/guardian-puente-reveal-v001-watch-410x502.png | 453922 | 410×502 | 1b1edb0705884a8ec50ffdc1d12a7c29057e8186224989e6e539144a0ee0c677 |
| RB05-004:reveal:v001 | design/enemies/guardian-puente-reveal-v001-comparativa.png | 618901 | 688×552 | bb5558f635a1606a32a0ac468b089ef5c12d55e7e0393ffeffd9d334474c39b5 |
| RB05-055:entry-suspension-s01:v002 | design/enemies/rm05-qa/hilandera-s01-joint-retouch-v002.png | 39597 | 224×192 | f68bd976179b3683d0d9f301fa59453b197b870ce00da1a1a6591e74aba9ef9d |
| RB05-055:entry-suspension-s01:v002 | design/enemies/rm05-qa/hilandera-joint-retouch-comparativa-v002.png | 74408 | 940×510 | 882adadde9be58c7fca5d833816f0e2e1da6aa5c4be80fbd0dea5e87883a7b97 |
| RB05-055:entry-suspension-s01:v002 | design/enemies/rm05-qa/hilandera-s01-joint-context-410x502-v002.png | 416897 | 410×502 | 9b5b558a83314ac6b61a5c1ae0a97c68070a07471faa98fd43ff74a2ee1c7859 |
| RB05-055:entry-grounded-s02:v002 | design/enemies/rm05-qa/hilandera-s02-joint-retouch-v002.png | 39809 | 224×192 | 1c3ce13c869d41ef4cd43b79f01e6eb26e23f6e591447d408b5430c7341c2cd6 |
| RB05-055:entry-grounded-s02:v002 | design/enemies/rm05-qa/hilandera-s02-joint-context-410x502-v002.png | 415783 | 410×502 | 067574d776dddaad1350346ed4899a7914ae2aedc045ec939d2f009febe55e67 |
| RB05-008:reveal:v001 | design/enemies/bestia-raices-reveal-v001-master.png | 3088934 | 1133×1388 | 5293f17f2a3739189f0117c6ca39b2c18a9b4c6453ddca4875959a65ba6e6ad4 |
| RB05-008:reveal:v001 | design/enemies/bestia-raices-reveal-v001-watch-410x502.png | 466131 | 410×502 | e861740cfe28900a0e82ea5034971db56196e998519ae71e48e16991ea42c127 |
| RB05-008:reveal:v001 | design/enemies/bestia-raices-reveal-v001-comparativa.png | 670779 | 900×552 | 931ff27b0f8e532e4902d608c657eefbc90ca199e59bb15a14dce0f871cfd363 |
| RB05-055:lateral-custody-qa:v001 | design/enemies/rm05-qa/rb05-hilandera-lateral-gate-v001.png | 78932 | 960×596 | b2a814c1b084df4708ead0a4f7bea9dbce76098c5fffc38cd04d36bca45c4a2a |

## Maela

Studio-state e23966cf4e9f571be7e723e073a91cbe0bbb14ab confirma #14 cordial y #13 seria sobre los maestros exactos. #26 y #27 son decisiones independientes sobre alpha 128, registrados en RB01. Los antiguos PNG RGB 128 en el override RB05 tienen SHA distintos y no heredan decisión: se clasifican evidencia auxiliar para impedir fallback como primary en review_center._make_delivery. No cambiar ruta/bytes ni la evidencia de los otros seis registros. Gates runtime conservados. Maela sorpresa #295 aún candidata sin preview.

## Verificación de documentos RB08 aportados al chat

Se abrieron los JSON exactos lateral-anticipation-manifest-v001 y lateral-light-qa-v002. Se cotejaron binarios locales disponibles: 3/4 fuentes y 2/4 outputs v001, 3/5 fuentes y 2/3 outputs v002 coinciden con SHA declarados (10 comprobaciones por documento acumuladas, 7 archivos únicos; no implican recepción). Faltantes locales: base-v014, base-original-v014, context/review v001 y review v002. Medición independiente K0→v001 2788, v001→v002 1163, x>=80 exacto, alfa v001/v002 exacta, apoyos supervivientes y>=132/x>=55 exactos. No es validación física; ambos JSON conservan NOT_VERIFIED en anatomía/percepción/runtime. Mantener #335 gate, RB08 corregir raíz y RB07 reserva. #251 sin dictamen nuevo. Ivar #16/#18 asignadas a RB11. Quebravientos generación no válida descartada. No cerrar solicitudes.
