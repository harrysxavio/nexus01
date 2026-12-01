# Guía operativa de validaciones de escenarios
Complementa ENVIRONMENT_VISUAL_QA_STANDARD_V001. El responsable de producción ejecuta QA digital y registra evidencia; el propietario no necesita programar ni instalar herramientas para aprobar arte. La revisión artística y prueba física no se delegan ni se declaran realizadas sin evidencia.
## QA digital antes de entregar
1. Confirmar fondos independientes, día y noche, sin texto ni actores; dimensiones 410×502, masters conservados.
2. Confirmar tamaño y orden RGB565 LE; 410×502×2 = 411640 bytes. Leer nuevamente como uint16 little-endian y comparar con codificación esperada. El formato real del driver aún requiere comprobación física.
3. Confirmar geometría: misma imagen con iluminación por píxel y recorte idéntico implica transformación espacial identidad; si la noche proviene de otra generación, medir al menos cinco anclas comparables y comprobar caminos/colisiones. No declarar 0 px solo por similitud visual.
4. Comparar escenarios nativos lado a lado y GIF alternante. Evaluar estilo, materiales, sombras y legibilidad. Registrar diferencias y revisión humana. No imponer un mismo paisaje a todos los biomas.
5. Integrar únicamente sprites vigentes de RB01, a escala aprobada, ancla de pies, oclusión y marcha. Registrar pendientes cuando no estén disponibles.
6. Verificar archivos, manifiesto de hashes y ZIP; documentar resultados en ficha Markdown y QA JSON. Confirmar listados de Drive y lectura GitHub.
## Revisión del propietario sin dispositivo
Abrir la comparación día/noche y la lámina de escenarios desde Drive. Verificar belleza, identidad visual, que casas/puentes/caminos no se muevan y legibilidad nocturna. No requiere instalar Python ni usar terminal.
## Prueba física cuando exista visor autorizado
No copiar imágenes esperando visualización automática. No flashear un firmware no verificado. Se requiere un visor compatible con la placa y controlador exactos, método seguro de carga y respaldo del firmware existente. Cuando exista, suministrar pasos de instalación/carga específicos y archivos de prueba. El propietario deberá observar colores, orientación, recorte, nitidez y legibilidad día/noche y compartir foto o video si detecta errores. El responsable de implementación medirá tiempo de carga, memoria libre, FPS cuando aplique, consumo y orden de bytes; no inferir resultados de una vista HTML/PNG. Sin visor y dispositivo, estado físico pendiente.
## Evidencia y aprobación
Estados independientes: QA de archivo, coherencia geométrica, revisión artística humana, integración de sprites y prueba física. Cada prueba pasa/falla/pendiente con método y evidencia. No cambiar estado automáticamente por haber subido un archivo.
