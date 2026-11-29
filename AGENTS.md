# Instrucciones para agentes de desarrollo

Leer README.md, docs/DESIGN_V02.md, design/README.md y el resto de docs/ antes de modificar. ESTADO: diseño v0.2 en revisión. No implementar firmware/backend ni ampliar alcance hasta aprobación explícita del dueño; si hay conflicto, priorizar la propuesta v0.2 para revisión, no asumir aprobación. prototype/index.html es prototipo histórico v0.1, no fuente normativa.

Mantener resolución lógica 410×502, arquitectura modular, objetivos táctiles y funciones locales sin Internet. Documentar decisiones, comentar código, separar simulaciones de servicios reales. No asumir pines, drivers ni versiones LVGL: validar ejemplos oficiales del modelo exacto. No incorporar claves, tokens, datos personales ni recursos sin derechos. IA no decide resultados autoritativos. Añadir pruebas y registrar limitaciones. Ramas feature/* y PR; no expandir alcance sin aprobación.
