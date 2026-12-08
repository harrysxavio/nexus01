# RB05 / RM-05 — Hilandera Negra · RuneMotion M0.1
Fecha 2026-12-08 (America/Santiago). Estado: **EN REVISIÓN — intake comprobado, entrega final BLOQUEADA**. Dueño RB05. [Manifiesto de intake y QA](../design/enemies/rm05-hilandera-intake-v001.json). No ampliar catálogo ni sustituir arte aprobado. Solo RB05-055 y NPC de reserva si se justifican. RB08 produce clips; RB07 dirige planos; RB10 acepta cobertura. Se suspende el bloque histórico de cinco diseños y demás P1/P2 sin eliminarlos. Cero arte/poses nuevas, cero clips, cero firmware; no cambios narrativos ni mecánicos.

## 1. Fuentes y coordinación
Leídos en main [plan RB10 rev002](RB10_RUNEMOTION_M01.md) blob 78e08fe6181213f4a56bdffd69c6b4a6dce2d519, AGENTS blob 95221778af608c6f87bfba3eea552f680ed921a5, [inventario RB05](RB05_BESTIARIO_INVENTARIO_V002.md) blob 1fbf16573d04be9dd675d057e714f2cb27a50ae9, [A20](adventures/RB03/RB-A20-reina-hilos-negros.md) blob defc32cb347affdcb800d1492ea61e343183ccf9, [RB07-RIG-001](../design/characters/RB07_RIG_REQUIREMENTS_V001.md) blob b8dafefd60a17ec038f2927352d05a81fc68c841, CHARACTER_CREATION_STANDARD, CHARACTER_RIG_STANDARD v0.20, RIG_LAB_HANDOFF, ART_BIBLE_V013, design/ASSET_CATALOG, design/DELIVERY_PROTOCOL y las dos skills del repo (director y character-rig). Otras ramas cotejadas: [RM-02 PR #8](https://github.com/harrysxavio/nexus01/pull/8) 9aa6f30 (informe: NPC no requeridos, S04 único pulso, defensa sin T07, checkpoint técnico si falta seguridad); [RM-03 PR #7](https://github.com/harrysxavio/nexus01/pull/7) 10864fc (C faltante, geometría/huellas/oclusiones por verificar); [RM-08-A PR #6](https://github.com/harrysxavio/nexus01/pull/6) d9f5c8a (hash de Hilandera coincide, H01–H05 faltantes, mapa anatómico pendiente); [RB07 PR #3](https://github.com/harrysxavio/nexus01/pull/3) c0b8db9 (storyboard histórico en revisión). Todos abiertos al consultar; no se modifican ni fusionan. No tratar propuestas como decisiones integradas. No se localizó RM-07 final en árbol main consultado; no prueba de inexistencia fuera de ese árbol. Plan rev002 prevalece sobre prioridad P1 histórica de RB05-055; P0 en este slice solamente.

## 2. Inventario real
| Recurso/ruta espejo | Estado | Evidencia |
|---|---|---|
| design/enemies/hilandera-negra-turnaround-360.png | REUTILIZAR como maestro; ADAPTAR para sprite | Aprobación visual 2026-12-02 registrada. Drive carpeta enemies: 1554876 bytes. Descarga raw 1554876 bytes, PNG 1916x821 RGB, SHA-256 idéntico al original montado: 3c1f0c2c7d1bd5436edd7df8335928951373a84a9453190f3d3d3dc7d92c7568. No PNG en árbol main consultado. |
| design/npcs/edris-turnaround-360.png | RESERVA | 2116101 bytes, original local 2172x724 RGB, SHA-256 c1cc9ea765711a9ba3ad98341e93b9a60e680ace09fd428cc51cdeeb7aa63f52; nombre/tamaño en Drive coinciden; hash remoto NPC no comprobado. |
| design/npcs/fen-turnaround-360.png | RESERVA | 1912791 bytes, original local 2172x724 RGB, SHA-256 2c1b2ead628025216bc8c398bf88cf0c39247cff56a6a84ea450d05c4c1cf664; nombre/tamaño en Drive coinciden; hash remoto NPC no comprobado. |
| PNG RGBA neutral con sombra independiente | FALTANTE | Maestro RGB opaco, fondo gris y sombra dibujada. No alfa ni celda/pivote técnicos. |
| Hoja de identificación de 8 patas y vistas ocultas | BLOQUEADO para entrega final | Inspección directa de maestro: oclusiones, no trazabilidad de 8 patas individuales. Definir esquema abajo; no redibujar maestro todavía. |
| H01–H05 | FALTANTE | Ningún atlas/GIF de Hilandera encontrado por listado enemies y árbol main no truncado; RM-08-A coincide. No afirmar inexistencia en otros espacios. |
| Previews RB05 históricos 410x502 y GIF composición | ADAPTAR solo como referencia de encuadre | Existieron prototipos de cámara con Ressa sustituta de Raider; no Tovan técnico, no clips articulados, no validación de escala. No usar como referencia anatómica. |
| Escala, huella, posiciones, máscaras, sockets técnicos | BLOQUEADO | RM-03 cámara C falta, RM-04 y RM-07 por reconciliar. |
| Edris/Fen retratos, clips | FUERA DE ALCANCE | RM-02 PR8 omite voz y presencia; solo si RB10 confirma necesidad. No producir retrato por defecto. |

## 3. Auditoría anatómica directa (G-A parcial)
Se abrieron el original y la descarga, se cotejó SHA-256 y se inspeccionó la fila de ocho orientaciones. Se prepararon ventanas de diagnóstico sobre píxeles existentes sin alterarlos (zoom nearest-neighbor para observar frente, tres cuartos y perfil, no exportación). Coordenadas locales en el manifiesto: ROI manuales aproximadas, no rectángulos de sprite, no límites de recorte. Orden observado izquierda→derecha: frente, 3/4 hacia derecha pantalla, perfil derecha, 3/4 posterior, espalda, 3/4 posterior opuesta, perfil izquierda, 3/4 hacia izquierda pantalla. Ocho posiciones observables no certifican ángulos ortográficos, lateralidad anatómica ni simetría. Abdomen globoso oscuro con trama ósea clara, cefalotórax bajo, ojos ámbar agrupados, apéndices bucales y patas segmentadas con marcas claras; conservar identidad y patrón, no crear otro arácnido.
- V01 frontal: seis terminaciones de patas distinguibles aproximadamente en (18,465), (50,478), (77,459), (187,458), (215,478), (242,465) del PNG. Son puntas aparentes, no seis contactos físicos probados. El resto puede estar oculto o no bien resuelto. No se concluye que haya seis patas anatómicas ni que haya ocho demostradas. No contar quelíceros/pedipalpos como patas locomotoras.
- V02 3/4 y V03 perfil: la profundidad solapa apéndices próximos/lejanos; no se puede seguir sin ambigüedad cada raíz desde cefalotórax hasta punta. El patrón del abdomen debe cotejarse entre vistas a escala fija. NO_VERIFICADO ocho patas coherentes. No reabrir aprobación estética sin corrección justificada; complementar solo lo necesario tras revisión RB10/RB08.
- Convención para futuro mapa: L1–L4 y R1–R4 por lado anatómico, de anterior a posterior; las raíces se asignan al cefalotórax, nunca al abdomen; quelíceros y pedipalpos por separado. Cada pose registra cadera/raíz, flexiones visibles, punta, contacto y oclusor; NULL si no visible. No reflejar vistas sin comprobación. Una vista dorsal/estudio de superficies ocultas solo si resuelve ambigüedad real, no ampliación ornamental.
- Mantener escala anatómica fija por vista comparable. La hoja no comparte escala técnica con Tovan v0.14 (96x112, pivote 48,108); NO fijar ratio de tamaño ni celda de Hilandera por alto del PNG. El encuadre debe admitir extensión de patas sin estirar ni encoger cuerpo. Medir con landmarks cefalotórax/abdomen, longitud de segmentos y alcance máximo, huella de apoyos; proyección puede cambiar ancho aparente. La sombra baked de la hoja se excluye de las medidas y se sustituye por sombra separada solo en adaptación autorizada.
- Propuesta de contrato: ground_pivot = referencia estable del centro de la huella neutral (no centro de celda arbitrario); body_center, threat_front_legs y contactos por pata/pose, orden de capas lejanas/cuerpo/patas próximas según visibilidad. Todos los valores de runtime siguen NULL hasta medición real. No extrapolar coordenadas de ROI a sockets de producción.

## 4. Demanda mínima RM-05 → RB08
H01–H05 son familias de demanda de RB07-RIG-001, no IDs de archivos ni cinco clips nuevos obligatorios. Poses propuestas como especificación; no se han dibujado. H01/H02 primero. H03–05 reutilizar fases si pasan QA, no cinco animaciones independientes por obligación.
| ID | Poses clave candidatas | Contacto y oclusión | Condición |
|---|---|---|---|
| H01 combat_idle | K0 neutral frontal/3-4 | apoyo estable de patas; respiración secundaria del cuerpo sin arrastre de pies; resolver patas ocultas | espera, no daño |
| H02 threat_raise | K1 compresión, K2 elevación anterior mantenible | conservar apoyo posterior/medio, patas delanteras L1/R1 como candidatos a levantar; confirmar estabilidad, sin salto durante hold | anuncio antes de decisión; no temporizador ni coste |
| H03 lunge | K2→K3 impulso/avance→K4 contacto | pose completa si cambia apoyo; traslación del compositor o root motion, no ambos; contacto depende de resultado | solo después de resolver/persistir; diferenciar suelo de actor |
| H04 ground_impact | K4 contacto suelo | puntas delanteras en ancla suelo validada; polvo externo RB04 si binding válido | solo suelo realmente golpeado; posible fase H03 |
| H05 recover | K5 recuperación estable | replantar apoyos, peso vuelve a postura según estado real | reutilizar fase H03 si natural, no reset de posición ni victoria inventada |

Rama esquiva exitosa: H03/H04 con impacto de suelo si confirmado, jamás daño/T05. Defensa: H03 con contacto confirmado según motor, H04 solo si suelo real, H05 recuperación; no animar ofensiva de Tovan T07 P1. G01 opcional, no necesario para entregar fuente. El anuncio H02 puede mantenerse sin ejecutar embestida ni daño. Checkpoint/retirada válida; no S05–S08 ni rescate, victoria o derrota inventados. Si clip falta, usar pose aprobada y texto/estado veraz; si aún no hay pose aprobada, solo fallback textual/fixture explícito. No simular ataque trasladando un idle.

## 5. QA y dependencias
| Control | Resultado |
|---|---|
| PNG fuente, nombre, tamaño, lectura y hash de descarga vs original | PASS (1554876 bytes, 1916x821 RGB, SHA arriba) |
| Identidad visual aprobada del maestro | PASS según registro de propietario, no aprobación técnica |
| 8 orientaciones observadas | PASS para conteo de posiciones; ángulos y asimetrías NOT_VERIFIED |
| Identidad trazable de ocho patas, raíces y oclusión | NOT_VERIFIED / bloqueante |
| Alfa y separación de sombra | NO CONFORME como sprite runtime (maestro RGB, no se altera) |
| Medidas a escala común, pivote, huella y contacto con escenario | NOT_VERIFIED / bloqueante |
| Poses clave, continuidad, GIF, atlas, preview P0 real | FALTANTE / no ejecutado |
| Prueba física | NO EJECUTADA / sin autorización |

| Bloqueo | Dueño | Siguiente acción mínima |
|---|---|---|
| RM05-B01 (P0) ocho patas y oclusiones | RB05 con RB08 | Revisar maestro hash comprobado, trazar L/R1–4 en vistas P0; si alguna raíz no verificable, preparar solo estudio auxiliar de anatomía tras autorización de micro-lote. No sustituir maestro. |
| RM05-B02 (P0) escala relativa y huella | RB01/RB02/RB07 con RB05 | Confirmar Tovan v0.14, mismo plano/escala, superficie C, anclas de inicio, columna, contacto, cobertura y salida. Validar pose en 410x502 sin reescalar por postura. |
| RM05-B03 (P0) cues y resultado | RB03/RB07 | Reconciliar PR8 y storyboard RM-07; cerrar condiciones H02/H03/H04/H05, sin daño por render. |
| RM05-B04 (P0) generación y QA de clips | RB08 | Tras G-A/G-B y poses revisadas, producir micro-lote H01/H02; QA GIF real, cuadro a cuadro, 410x502; luego H03/H04 y H05 según demanda. No abrir P1. |
| RM05-B05 (opcional) polvo/impacto | RB04 | Cotejar binding y socket ground de contacto, sin nuevo poder ni requisito para esquiva. |

## 6. Entrega y punto de parada
Maestro único permanece en ruta design/enemies/hilandera-negra-turnaround-360.png (Drive espejo). No se sube copia, no se publica ID privado de Drive. Manifiesto JSON en ruta hermana existente design/enemies/ y este informe constituyen el intake de RB05. Binario original en Drive, no commit de PNG. Ruta candidata para exportación posterior se acuerda con RB08/RB10 sin crear carpeta ni duplicar fuente ahora. No se han generado nuevos binarios. La comprobación de hash se hizo sobre descarga real y original local; no es solo coincidencia de tamaño.
Siguiente acción mínima: RB10 recibe este PR, cruza RM-02/03/04/07/08 y autoriza el micro-lote único. RB05 entrega mapa de apoyos trazable y, solo si procede, 2–3 poses maestras para revisión conjunta con RB08, comenzando por K0/K1/K2. Si la revisión anatómica falla, producir únicamente la referencia auxiliar necesaria, no una criatura nueva ni un rig completo. No certificar G-A/G-B global ni continuar a P1. 
