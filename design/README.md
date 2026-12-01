# Rune-Boy — centro de revisión visual
GitHub es la fuente oficial. El chat se usa para decisiones y feedback, no para distribuir imágenes sueltas como entrega final. Mantener enlaces históricos; los directorios por disciplina son el punto de entrada actual.

| Disciplina | Carpeta | Estado |
|---|---|---|
| UI | [ui/](ui/README.md) | wireframes históricos; diseño final pendiente |
| UX | [ux/](ux/README.md) | flujos históricos + especificación |
| Marca | [branding/](branding/README.md) | dirección aprobada; emblema candidato |
| Raiders | [characters/](characters/README.md) | ancla Tovan publicada; sprites piloto pendientes de transferencia |
| NPC | [npcs/](npcs/README.md) | planificados |
| Enemigos | [enemies/](enemies/README.md) | planificados |
| Ambientes | [environments/](environments/README.md) | planificados |
| Mapas | [maps/](maps/README.md) | atlas esquemático |
| Equipo | [equipment/](equipment/README.md) | conceptos |
| Efectos | [effects/](effects/README.md) | conceptos |
| Audio | [audio/](audio/README.md) | planificado |
| Previews | [previews/](previews/README.md) | históricos; Santuario v0.13 local pendiente |

[Inventario y producción](ASSET_CATALOG.md) · [Manifiesto de transferencia v0.13](asset-import-v013.json) · [Biblia visual](../docs/ART_BIBLE_V013.md).

Estados: pendiente → piloto → revisión → aprobado visual → validado en placa. Estado de transferencia separado: local/published. No declarar publicado sin verificar el archivo en GitHub ni aprobado sin decisión del propietario. Para feedback indicar ruta exacta + revisión + cambio solicitado. Cada lote incluye recursos fuente, exportaciones, metadatos y preview, cuando corresponda. Conservar entregables válidos; retirar recursos rechazados. No iniciar firmware ni backend.

## Entregas descargables y revisión
[Protocolo de entrega](DELIVERY_PROTOCOL.md) · [QA local de Tovan](characters/ursak/bambu/tovan/QA_V013.md). ZIP organizado v0.13 disponible en chat; binarios no publicados salvo ancla. No exigir HTML para revisión móvil.

## Actualización 2026-11-30 — almacenamiento gráfico en Drive
El propietario confirma Google Drive (carpeta RuneBoy compartida en chat) como almacén de transferencia de binarios. Se subieron los 17 archivos originales v0.13 individualmente bajo sus rutas exactas design/... y el ZIP organizado en la raíz. Listado de Drive verifica 17/17 nombres, ubicaciones y tamaños, sin duplicados de este lote; SHA-256 remoto no comprobado. Se crearon las 12 carpetas por disciplina. El manifiesto conserva estado GitHub separado: transferencia a Drive no equivale a commit de binarios. Los identificadores de carpeta privada no se publican en el repositorio público. En cada lote futuro, guardar fuentes, exportaciones y previews en Drive con rutas idénticas, actualizar manifiestos/documentación GitHub y verificar subida. No cambiar estado artístico ni de hardware por esta transferencia.

## Política de aprobación artística
Base activa Tovan v0.14. Conservar proporciones anatómicas y escala fija, no reescalar cada pose por altura total. Comparar al mismo tamaño antes de entrega. Retirar de Drive y árbol activo los recursos rechazados y sus referencias. No mantener copias de rechazo en las carpetas del proyecto; no reescribir historial Git sin instrucción específica. 
