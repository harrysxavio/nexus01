# Protocolo de entrega gráfica
Confirmado por el propietario: GitHub es la fuente oficial de documentación, decisiones, organización y recursos que puedan publicarse. Cuando el conector no admita transferir los binarios, entregar ZIP descargable con rutas relativas exactas a la raíz del repo, hashes y manifiesto; mostrar previews en chat solo cuando sean útiles para revisión. No confundir entrega descargable con publicación en GitHub. Mantener actualizada la documentación en cada entrega.
## Lote v0.13
- ZIP original plano: rune_boy_visual_v013.zip (17 archivos).
- ZIP alternativo organizado: RUNE-BOY_v013_importar_a_nexus01.zip (17 archivos, 9559072 bytes; SHA256 6c43caafd3038379c727cd877ce5d8291e68f38d45fa5421434c84025dfa8fc7). Extraer en raíz de clon nexus01 para conservar design/...; revisar conflictos y hacer commit/push manual. No extraer dentro de design (duplicaría la ruta). El ZIP organizado no es entrada para tools/import_art_pack.py, que consume el ZIP plano.
- [Manifiesto de origen/destino](asset-import-v013.json): bytes verificados localmente. Solo ancla publicada en ruta organizada; otros 16 archivos descargables pendientes de publicación.
- [QA local](characters/ursak/bambu/tovan/QA_V013.md).
- [Metadatos de clips con rutas organizadas](characters/ursak/bambu/tovan/clip-manifest.json); conservar animations.json original al importar.
Después de subir, verificar archivos y hashes en rama, actualizar manifest/status y enlazar previews. No cambiar estado por anticipado. La revisión en placa sigue pendiente.

## Actualización 2026-11-30 — almacenamiento gráfico en Drive
El propietario confirma Google Drive (carpeta RuneBoy compartida en chat) como almacén de transferencia de binarios. Se subieron los 17 archivos originales v0.13 individualmente bajo sus rutas exactas design/... y el ZIP organizado en la raíz. Listado de Drive verifica 17/17 nombres, ubicaciones y tamaños, sin duplicados de este lote; SHA-256 remoto no comprobado. Se crearon las 12 carpetas por disciplina. El manifiesto conserva estado GitHub separado: transferencia a Drive no equivale a commit de binarios. Los identificadores de carpeta privada no se publican en el repositorio público. En cada lote futuro, guardar fuentes, exportaciones y previews en Drive con rutas idénticas, actualizar manifiestos/documentación GitHub y verificar subida. No cambiar estado artístico ni de hardware por esta transferencia.

## Política de aprobación artística
Base activa Tovan v0.14. Conservar proporciones anatómicas y escala fija, no reescalar cada pose por altura total. Comparar al mismo tamaño antes de entrega. Retirar de Drive y árbol activo los recursos rechazados y sus referencias. No mantener copias de rechazo en las carpetas del proyecto; no reescribir historial Git sin instrucción específica. 

## Paquete v0.13 retirado
No importar el ZIP v0.13 ni usar su importador para recuperar recursos obsoletos. Se retiró ZIP de Drive y archivos sustituidos; el manifiesto registra estado retirado. Mantener solo referencias activas y fuentes/dependencias únicas. Consultar design/characters/ursak/ACTIVE_ASSETS.md.


## RB11 — espejo de ejecución DON-SERVER
Aplicar [orden Ola 4 RB11](../docs/RB10_RUNEMOTION_M01_OLA4_RB11.md). Drive conserva fuentes y binarios de transferencia; RB11 mantiene espejo privado, rutas originales y derivados fuera del clon, verifica SHA y registra discrepancias sin sobrescribir. GitHub conserva metadatos/código/QA y publicación binaria explícita y mínima; no importar bibliotecas masivas, paquetes retirados o candidatos como aprobados. Rclone solo lectura y solo tras renovación OAuth confirmada. RB11 no puede subir a Drive: entregar paquete privado y manifiesto al custodio/propietario para transferencia autorizada; registrar local/Drive/GitHub por separado. Ninguna purga remota ni cambio de alcance de credenciales. No publicar IDs privados o datos de servidor. Se mantiene prohibición de reimportar v0.13. Prototipo y paquetes siguen sujetos a puertas de RB10.


## NEXUS Studio — entrega normalizada v001
Aplicar [estándar RB10](../docs/RB10_NEXUS_STUDIO_STANDARD_V001.md) y [esquema](studio/delivery-schema-v001.json). Conservar manifiestos originales; RB11 normaliza en índice privado, no obliga a reescribir biblioteca. Entregas nuevas con ID/revisión, propietario, categoría, rutas lógicas, SHA/bytes, evidencias, dependencias, criterios y estados independientes. Excepciones semánticas por delta del custodio bajo design/studio/overrides/ si necesario. Identidad lógica/versionada separada del hash; duplicados de bytes no comparten aprobación automáticamente. Históricos/candidatos/sin clasificar visibles con etiqueta si seguros, retirados solo metadata según política, no restaurar v013. Observaciones/decisiones append-only privadas, exportar solo decisión sanitizada autorizada por PR, no alterar originales. Drive solo lectura para RB11; GitHub no aloja catálogo privado ni binarios masivos. No expandir RuneMotion por catalogación.
