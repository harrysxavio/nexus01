# RB05 — Inventario maestro inicial v001
**Histórico:** consultar [registro operativo v002](RB05_BESTIARIO_INVENTARIO_V002.md) para fechas, estado y entrega a Rig Lab.
Fecha: 2026-12-01. Estado: inventario de preproducción, propuesta para revisión; no canon nuevo, ni aprobación visual o técnica. Fuente congelada: main f79846c132867d099df200614f0496b1ef50555f.

## Cobertura y límites
22 aventuras generales (PILOT_V010 + A01–A21); nueve arcos personales P01–P09, 27 capítulos en 11 archivos. Se recuperaron los 33 archivos narrativos (incluido piloto), revisando fichas, reparto, indicaciones de producción y pasajes de encuentros. Inventario inicial de identidades y grupos con necesidad de arte; no es una auditoría exhaustiva de cada figurante, mención, escena alternativa ni de todos los diseños fuera de carpetas oficiales. Los 9 Raiders jugables quedan en RB01. Pueblos de atlas no presentes en guion quedan en reserva, no se añaden como actores confirmados. El atlas menciona un Sorel archivista Vesperi; no fusionar con aprendiz de A06/A17 sin autorización. Ressa Ruvani y Basto Talmeri se vinculan con ATLAS_V09. El tamaño, raza de NPC no especificados y origen de criaturas permanecen abiertos. Categoría 4 (criaturas mágicas) sin asignación confirmada; no inferir magia por apariencia. Jefes no equivalen a legendarios. El Vestigio A05 es un candidato de entidad ambiental sin cuerpo confirmado. El Durmiente A07 es escenario/vestigio, no actor activo. No fabricar sprites de personajes solo mencionados; evaluar retrato opcional.

## Prioridad y estados
P0 piloto y pruebas de escena; P1 acción (Hilandera primero tras piloto, luego Centinela A15 y otras amenazas según dependencias); P2 reparto principal de campaña/arcos; P3 memorias y ambientación. Prioridades de producción propuestas, no orden de juego. Importancia: rol descrito por fila; N narrativo no implica protagonista. I=idle; T=hablar; W=caminar; R=reacción. Animación es propuesta mínima según escena, no implementación. Ningún diseño individual previo verificado en las carpetas oficiales enemies/npcs (ambas vacías en Drive al momento de consulta; GitHub contiene sus README); no descarta artes dispersos. Todos pendientes de diseño salvo ficha conceptual inicial del guardián (en revisión); toda revisión de arte, rig, sprites y placa pendiente. Apariciones adicionales incluyen referencias/eco solo donde anotado; una referencia no implica presencia. IDs editoriales provisionales RB05-### asignados una vez por fila, no IDs runtime; no cambiar canon. Las filas de grupos representan un requerimiento gráfico reutilizable, no individuos numerados ni población total.

| ID provisional | Identidad | Origen | Apariciones adicionales | Categoría | Importancia/función | Prioridad | Animaciones propuestas | Diseño previo / estado |
|---|---|---|---|---|---|---|---|---|
| RB05-001 | Ressa | PILOT | A03,A05,A16,A19,P04 | 8 NPC narrativo | Viajera Ruvani, mapas y cuerda | P0 | I,T,W,R,acción cuerda; descanso | No verificado / pendiente |
| RB05-002 | Basto | PILOT | A03,A04 (eco),A16,A19,P04 | 8 NPC narrativo | Talmeri, rescatado, reparador de faroles | P0 | I,T,W,R,rescate; farol | No verificado / pendiente |
| RB05-003 | Niña Ruvani | PILOT | A04 (eco),P01.C2 (presencia) | 8 NPC narrativo | Farol para su abuelo | P0 | I,T,R,salto/entrega | No verificado / pendiente |
| RB05-004 | Guardián del puente | PILOT | Retorno piloto | 6 Guardián/entidad | Sostiene puente; peligro y rescate | P0 | I,levantarse,manos alzadas,sostener,inclinar,bajar brazos,estado final | No verificado / concepto en revisión |
| RB05-005 | Maela | A01 | P04.C1 | 8 NPC narrativo | Posadera | P2 | I,T,R,servir; carta | No verificado / pendiente |
| RB05-006 | Ivar | A01 | — | 8 NPC narrativo | Viajero y despedida | P2 | I,T,R | No verificado / pendiente |
| RB05-007 | Neral | A02 | Retorno A02 | 8 NPC narrativo | Recolector | P2 | I,T,W,R,recoger cesta | No verificado / pendiente |
| RB05-008 | Bestia bajo las raíces | A02 | A07 (eco, no presencia) | 2 Neutral/defensiva | Lomo ancho, líquenes, pata atrapada; neutral defensiva | P1 | I,agitar,rugir,liberar,retirada | No verificado / pendiente |
| RB05-009 | Mercader de harina | A03 | Retorno A03 | 7 NPC cotidiano | Negociación y transporte | P2 | I,T,R,gesto saco | No verificado / pendiente |
| RB05-010 | Panaderos del valle | A03 | Retorno A03 | 7 NPC cotidiano | Reparto de harina | P2 | I,T,servir (grupo) | No verificado / pendiente |
| RB05-011 | Lume | A04 | A19,P01.C2,P03 | 8 NPC narrativo | Cuidadora de faroles | P2 | I,T,W,encender farol | No verificado / pendiente |
| RB05-012 | Vecinos y coro de Linternas | A04 | A19,P01 (condicional) | 7 NPC cotidiano | Comunidad y canto | P3 | I,T,gesto colectivo | No verificado / pendiente |
| RB05-013 | Vestigio de la cripta | A05 | — | 6 Guardián/entidad | Esfera y voz de pared; entidad no confirmada | P2 | luz y proyección por capas; sin rig humanoide | No verificado / pendiente |
| RB05-014 | Edran | A06 | A17 | 8 NPC narrativo | Campanero, audición parcial | P2 | I,T,R,registro/campana | No verificado / pendiente |
| RB05-015 | Ilea | A06 | — | 8 NPC narrativo | Arriera | P2 | I,T,W,R,rescate | No verificado / pendiente |
| RB05-016 | Sorel (aprendiz de campanero) | A06 | A17 | 8 NPC narrativo | Aprendiz; homónimo del atlas sin confirmar identidad | P2 | I,T,W,R | No verificado / pendiente |
| RB05-017 | Vela | A07 | — | 8 NPC narrativo | Cuidadora de frutales | P2 | I,T,W,R | No verificado / pendiente |
| RB05-018 | Odrim | A07 | — | 8 NPC narrativo | Guardabosques | P2 | I,T,W,R | No verificado / pendiente |
| RB05-019 | Nima | A07 | — | 8 NPC narrativo | Aprendiz | P2 | I,T,W,R,libreta | No verificado / pendiente |
| RB05-020 | Ave pequeña de Sylvar | A07 | — | 1 Fauna ambiental | Plumas verdes, cola brillante | P2 | I,aleteo,vuelo breve | No verificado / pendiente |
| RB05-021 | Ave grande de Sylvar | A07 | — | 2 Neutral/defensiva | Plumón oscuro, alas protectoras; parentesco con ave pequeña no confirmado | P2 | I,descenso,alas abiertas,aviso,retirada | No verificado / pendiente |
| RB05-022 | Meran | A08 | — | 8 NPC narrativo | Maestro artesano | P2 | I,T,trabajo | No verificado / pendiente |
| RB05-023 | Dalia | A08 | — | 8 NPC narrativo | Aprendiz de grabado, hija de Meran | P2 | I,T,grabar | No verificado / pendiente |
| RB05-024 | Varek | A08 | — | 8 NPC narrativo | Seguridad de galería | P2 | I,T,W,R | No verificado / pendiente |
| RB05-025 | Centinela sin nombre | A08 | A15 (eco) | 6 Guardián/entidad | Peligro de galería, distinto de A15 | P1 | I,alzada,golpe,retorno | No verificado / pendiente |
| RB05-026 | Hessa | A09 | A21 | 8 NPC narrativo | Panadera | P2 | I,T,W,R,evacuación | No verificado / pendiente |
| RB05-027 | Teren | A09 | A21 | 8 NPC narrativo | Vigilante | P2 | I,T,W,R,alerta | No verificado / pendiente |
| RB05-028 | Alis | A09 | — | 8 NPC narrativo | Vidriera | P2 | I,T,inspección | No verificado / pendiente |
| RB05-029 | Sada | A10 | — | 8 NPC narrativo | Arriera, tazas | P2 | I,T,W,R | No verificado / pendiente |
| RB05-030 | Bren | A10 | — | 8 NPC narrativo | Cocinero, especias | P2 | I,T,W,R,distracción | No verificado / pendiente |
| RB05-031 | Orel | A10 | — | 8 NPC narrativo | Explorador | P2 | I,T,W,R | No verificado / pendiente |
| RB05-032 | Criaturas de lomo bajo de Ashkar | A10 | — | 3 Hostil situacional | Tres siluetas, rodean carro; motivación no confirmada | P2 | I,rodear,olfatear,avanzar,retirarse | No verificado / pendiente |
| RB05-033 | Sira | A11 | — | 8 NPC narrativo | Barquera | P2 | I,T,remar,R | No verificado / pendiente |
| RB05-034 | Nel | A11 | — | 8 NPC narrativo | Cartógrafo | P2 | I,T,W,R | No verificado / pendiente |
| RB05-035 | Amon | A11 | — | 8 NPC narrativo | Pescador | P2 | I,T,R | No verificado / pendiente |
| RB05-036 | Liria | A12 | — | 8 NPC narrativo | Costurera | P2 | I,T,coser | No verificado / pendiente |
| RB05-037 | Evar | A12 | — | 8 NPC narrativo | Custodio de recuerdos | P2 | I,T,R | No verificado / pendiente |
| RB05-038 | Telsa | A12 | — | 8 NPC narrativo | Mensajera | P2 | I,T,W,R | No verificado / pendiente |
| RB05-039 | Amara | A13 | P05 | 8 NPC narrativo | Agricultora | P2 | I,T,W,R | No verificado / pendiente |
| RB05-040 | Doren | A13 | P05 | 8 NPC narrativo | Molinero | P2 | I,T,R | No verificado / pendiente |
| RB05-041 | Fenn | A13 | P05 | 8 NPC narrativo | Aprendiz de riego, distinto de Fen | P2 | I,T,W,R | No verificado / pendiente |
| RB05-042 | Iri | A13 | — | 8 NPC narrativo | Comerciante | P2 | I,T,R | No verificado / pendiente |
| RB05-043 | Seln | A14 | — | 8 NPC narrativo | Guardia mercante | P1 | I,T,W,R,defensa | No verificado / pendiente |
| RB05-044 | Ossa | A14 | P07 | 8 NPC narrativo | Encuadernadora | P1 | I,T,R,libro | No verificado / pendiente |
| RB05-045 | Veyran, Custodio de la Ceniza | A14 | A17 (referencia, no presencia) | 9 Combatientes/antagonista | Antagonista recurrente | P1 | I,T,W,R,gestos; combate no presumido | No verificado / pendiente |
| RB05-046 | Orden del Umbral (combatientes) | A14 | A16 (emblema condicionado, no identidad) | 9 Combatientes/antagonista | Oleada; 1–3 siluetas | P1 | I,W,aviso,ataque,impacto,retirada | No verificado / pendiente |
| RB05-047 | Irae | A15 | — | 8 NPC narrativo | Capitana, protege refugiados | P1 | I,T,W,R,defensa | No verificado / pendiente |
| RB05-048 | Toren | A15 | — | 8 NPC narrativo | Herrero veterano | P1 | I,T,W,R,interacción cierre | No verificado / pendiente |
| RB05-049 | Centinela de las Cenizas | A15 | ENCOUNTERS_V012 | 5 Jefe | Jefe de cuatro pulsos, no A08 | P1 | I,aviso,golpe,oleada,vulnerable,inactivo | No verificado / pendiente |
| RB05-050 | Siluetas de brasas | A15 | — | 3 Hostil situacional | Oleada de jefe, origen indeterminado | P1 | aparición,avance,impacto,dispersión; 1–3 siluetas | No verificado / pendiente |
| RB05-051 | Grupo desconocido del campamento | A16 | — | 9 Combatientes/antagonista | Barrera móvil, filiación no confirmada | P1 | I,W,barrera,amenaza,retirada | No verificado / pendiente |
| RB05-052 | Mirea | A17 | — | 8 NPC narrativo | Encuadernadora itinerante, testimonio | P2 | I,T,R,cuaderno | No verificado / pendiente |
| RB05-053 | Irmel | A18 | P03,P07 | 8 NPC narrativo | Conservadora de inscripciones | P2 | I,T,R,escribir | No verificado / pendiente |
| RB05-054 | Laro | A18 | — | 8 NPC narrativo | Aprendiz de restauración | P2 | I,T,W,R | No verificado / pendiente |
| RB05-055 | Hilandera Negra | A20 | — | 5 Jefe | Araña gigante, cinco pulsos, apodo reina | P1 | I,p1 embestida,p2 hilo/pivote,p3 giro/tambaleo,p4 bloquear/recuperar,p5 ataque/cierre; derrota/expulsión/escape | No verificado / pendiente |
| RB05-056 | Edris | A20 | Retorno A20 | 8 NPC narrativo | Recolectora de tintes, busca compañero | P1 | I,T,W,R | No verificado / pendiente |
| RB05-057 | Fen | A20 | Retorno A20 | 8 NPC narrativo | Explorador joven, rescate independiente | P1 | I,T,R,liberación/traslado | No verificado / pendiente |
| RB05-058 | Sarel | A21 | — | 8 NPC narrativo | Mensajera local | P1 | I,T,W,R,señal/evacuación | No verificado / pendiente |
| RB05-059 | Saqueadores oportunistas | A21 | — | 9 Combatientes/antagonista | Oleadas no afiliadas a Orden | P1 | I,W,aviso,ataque,impacto,retirada | No verificado / pendiente |
| RB05-060 | Capitán del Cordón Rojo | A21 | — | 5 Jefe | Adversario con escudo, apodo de evento | P1 | I,aviso,guardia,ataque,impacto,transición,desenlace | No verificado / pendiente |
| RB05-061 | Nara | P01.C1 | — | 8 NPC narrativo | Mentora en recuerdo; ubicación actual abierta | P3 | retrato/pose de memoria opcional | No verificado / pendiente |
| RB05-062 | Oren | P01.C2 | P01.C3 | 8 NPC narrativo | Hortelano, no Orven | P2 | I,T,R,lectura/huerto | No verificado / pendiente |
| RB05-063 | Yara | P02 | — | 8 NPC narrativo | Encargada caravana | P2 | I,T,W,R,señal | No verificado / pendiente |
| RB05-064 | Talven | P02 | — | 8 NPC narrativo | Escolta veterano | P2 | I,T,W,R | No verificado / pendiente |
| RB05-065 | Dema | P02 | — | 8 NPC narrativo | Carretero joven | P2 | I,T,W,R,protección | No verificado / pendiente |
| RB05-066 | Criaturas moteadas de caravana | P02 | — | 3 Hostil situacional | Dos individuos, no A07 ni A10 | P2 | I,amenaza,paso,golpe,retirada | No verificado / pendiente |
| RB05-067 | Eiren | P03 | — | 8 NPC narrativo | Mentor ausente, recuerdo | P3 | retrato de memoria opcional | No verificado / pendiente |
| RB05-068 | Sena | P03 | — | 8 NPC narrativo | Artesana de instrumentos | P2 | I,T,R,inspección | No verificado / pendiente |
| RB05-069 | Ysel | P03 | — | 8 NPC narrativo | Viajera, testimonio consentido | P2 | I,T,R | No verificado / pendiente |
| RB05-070 | Branna | P04 | — | 8 NPC narrativo | Carpintera, antigua viajera | P2 | I,T,W,R | No verificado / pendiente |
| RB05-071 | Telmo | P04 | — | 8 NPC narrativo | Reparador de lámparas | P2 | I,T,W,R | No verificado / pendiente |
| RB05-072 | Serel | P05 | — | 8 NPC narrativo | Antiguo custodio y mentor | P2 | I,T,R; recuerdo si aplica | No verificado / pendiente |
| RB05-073 | Mirna | P05 | — | 8 NPC narrativo | Representante del consejo | P2 | I,T,R | No verificado / pendiente |
| RB05-074 | Ivala | P05 | — | 8 NPC narrativo | Alfarera | P2 | I,T,R | No verificado / pendiente |
| RB05-075 | Nelo | P05 | — | 8 NPC narrativo | Aprendiz mantenimiento | P2 | I,T,W,R | No verificado / pendiente |
| RB05-076 | Ardan | P06 | — | 8 NPC narrativo | Capitán de escoltas, no Veyran ni Irae | P2 | I,T,R | No verificado / pendiente |
| RB05-077 | Leth | P06 | — | 8 NPC narrativo | Conductora antigua de caravana | P2 | I,T,W,R | No verificado / pendiente |
| RB05-078 | Tarek | P06 | — | 8 NPC narrativo | Escolta joven | P2 | I,T,W,R | No verificado / pendiente |
| RB05-079 | Hald | P07 | — | 8 NPC narrativo | Anciano exhabitante | P2 | I,T,R | No verificado / pendiente |
| RB05-080 | Ilwen | P07 | — | 8 NPC narrativo | Familiar y custodia de archivo | P2 | I,T,R | No verificado / pendiente |
| RB05-081 | Belka | P07 | — | 8 NPC narrativo | Artesana de moldes | P2 | I,T,R | No verificado / pendiente |
| RB05-082 | Vessa | P08 | — | 8 NPC narrativo | Tía cartógrafa, recuerdo | P3 | retrato/pose opcional | No verificado / pendiente |
| RB05-083 | Iren | P08 | — | 8 NPC narrativo | Viajera, no Eiren ni Iri | P2 | I,T,W,R | No verificado / pendiente |
| RB05-084 | Darel | P08 | — | 8 NPC narrativo | Señalero de caminos | P2 | I,T,W,R | No verificado / pendiente |
| RB05-085 | Eda | P09 | — | 8 NPC narrativo | Remendadora de origen, memoria | P3 | retrato/pose opcional | No verificado / pendiente |
| RB05-086 | Jorel | P09 | — | 8 NPC narrativo | Vendedor ambulante | P2 | I,T,W,R | No verificado / pendiente |
| RB05-087 | Mavi | P09 | — | 8 NPC narrativo | Hortelana joven | P2 | I,T,W,R,semillas | No verificado / pendiente |

## Dependencias y siguientes controles
- RB01: CHARACTER_CREATION_STANDARD, ART_BIBLE_V013, CHARACTER_RIG_STANDARD, base Tovan v0.14, hojas Ursak de ocho orientaciones. Comparativa real antes de aprobación visual. No accesorios gratuitos. Rig offline y sprites preexportados.
- RB02: WORLD_ATLAS_RB_MAP_V001, ELDRATH_LOCATION_CATALOG_V001, ENVIRONMENT_VISUAL_QA_STANDARD_V001. No nuevos nodos; acceso y anclas pendientes según guion. A20 interior no validado. A21 reutiliza A09.
- RB03: ESTANDAR_NARRATIVO, CONTINUIDAD_NARRATIVA, VOLUMEN_IV, SAGA_MEMORIA_CAMINOS_V001, PILOT_V010 y arcos. Nombres y hechos nuevos candidatos. Separar secretos del paquete visible.
- RB04: ENCOUNTERS_V012, DUAL_AGENCY_V012, GUIDE_CODEX_V012 y design/effects. No asignar poder/daño nuevo; amenaza visible, resolución persistida antes de animar. A20 rescate de Fen independiente del desenlace del jefe.
- Hardware: 410×502, escala relativa fija, capas independientes, carga microSD candidata, prueba de placa pendiente. No prometer FPS; no implementar firmware.
- Almacenamiento: mantener design/enemies y design/npcs existentes; fichas y manifiestos GitHub, gráficos aprobados Drive con rutas equivalentes. No publicar IDs privados de Drive. Registrar descartes por estado sin conservar binarios rechazados activos. No crear carpeta nueva hasta acordar recurso y ruta. QA de figurantes pendientes: cuadrillas, familiares, viajeros, vecinos, refugiados, clientes y otros extras no requieren diseños individuales mientras no tengan función diferenciada.

## Registro
v001: extracción inicial y deduplicación explícita de elenco principal y grupos. Prioridades candidatas. Ningún arte generado o cargado por este inventario.
