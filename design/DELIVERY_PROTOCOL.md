# Protocolo de entrega gráfica
Confirmado por el propietario: GitHub es la fuente oficial de documentación, decisiones, organización y recursos que puedan publicarse. Cuando el conector no admita transferir los binarios, entregar ZIP descargable con rutas relativas exactas a la raíz del repo, hashes y manifiesto; mostrar previews en chat solo cuando sean útiles para revisión. No confundir entrega descargable con publicación en GitHub. Mantener actualizada la documentación en cada entrega.
## Lote v0.13
- ZIP original plano: rune_boy_visual_v013.zip (17 archivos).
- ZIP alternativo organizado: RUNE-BOY_v013_importar_a_nexus01.zip (17 archivos, 9559072 bytes; SHA256 6c43caafd3038379c727cd877ce5d8291e68f38d45fa5421434c84025dfa8fc7). Extraer en raíz de clon nexus01 para conservar design/...; revisar conflictos y hacer commit/push manual. No extraer dentro de design (duplicaría la ruta). El ZIP organizado no es entrada para tools/import_art_pack.py, que consume el ZIP plano.
- [Manifiesto de origen/destino](asset-import-v013.json): bytes verificados localmente. Solo ancla publicada en ruta organizada; otros 16 archivos descargables pendientes de publicación.
- [QA local](characters/ursak/bambu/tovan/QA_V013.md).
- [Metadatos de clips con rutas organizadas](characters/ursak/bambu/tovan/clip-manifest.json); conservar animations.json original al importar.
Después de subir, verificar archivos y hashes en rama, actualizar manifest/status y enlazar previews. No cambiar estado por anticipado. La revisión en placa sigue pendiente.
