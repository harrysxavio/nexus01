# Inventario activo y política de limpieza
Fecha: 2026-12-01. Solo recursos aprobados o dependencias técnicas justificadas.

- Hojas maestras: tres archivos `*-turnaround-360.png` en reference/ de cada personaje.
- Tovan: fuentes, sprites y GIF v0.14, v0.16, v0.17; sus manifiestos/QA. Conservar retrato único, ancla referenciada y pantalla base de Santuario mientras exista dependencia de composición. No usar versiones antiguas como base anatómica.
- Rig v0.19: conservar ZIP y archivos de revisión/metadatos mientras Rig Lab no confirme un sustituto reproducible. Separar piloto de sprites runtime.
- Tras aprobación y verificación de reemplazo, retirar el recurso sustituido de Drive y actualizar manifiestos e índices. No borrar fuentes únicas ni romper referencias. No mantener comparativas redundantes una vez cerrada la revisión. No reescribir historial Git ni vaciar papelera sin petición expresa.
- La rotación de ocho vistas fue aceptada artísticamente; la medición anatómica, orientación exacta, consistencia de accesorios asimétricos y rig siguen pendientes.

Retirados 16 archivos de Drive: 4 referencias de giro/comparación sustituidas, 8 archivos de Tovan v0.13 y 4 entregables redundantes del ZIP/preview v0.13. No volver a importar ese paquete antiguo.
