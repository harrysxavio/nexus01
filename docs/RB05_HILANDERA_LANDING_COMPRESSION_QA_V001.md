# RB05 — Hilandera, ensayo técnico de compresión en aterrizaje v001

Issue #251 / solicitud #90. No es una segunda clave de amenaza aprobada. Se conserva #269 y no se toca S01 ni runtime. Maestro y K0 originales intactos; K0 SHA 2e8b595dcbabb8d3ebbe52d5e6e0610bd6ee803042877ef3c6554c2b473f04c1.

## Método
Prueba offline de desplazamiento por triangulación de Delaunay, remapeo inverso baricéntrico y muestreo nearest, sin inventar nueva textura. Celda 224×192 RGBA. Desplazamiento del centro +8 px vertical; rodillas laterales se abren de 2 a 6 px, puntos distales y límites fijos. No se certifican longitudes anatómicas, raíz del hilo ni amenaza nueva. No se usa K2 bloqueada.

Controles (x,y,dx,dy) en píxeles: [[0,0,0,0],[223,0,0,0],[0,191,0,0],[223,191,0,0],[0,80,0,0],[223,80,0,0],[0,150,0,0],[223,150,0,0],[60,10,0,0],[190,10,0,0],[80,18,0,8],[180,18,0,8],[77,48,0,8],[181,48,0,8],[78,70,0,8],[180,75,0,8],[75,80,0,8],[133,80,0,8],[75,108,0,8],[133,108,0,8],[75,140,0,8],[132,140,0,8],[96,140,0,8],[62,67,-2,6],[55,87,-5,6],[36,100,-6,6],[32,121,-5,3],[65,115,-4,6],[62,130,-2,3],[148,76,1,8],[161,85,4,6],[175,103,6,6],[190,113,4,4],[150,110,4,6],[154,126,4,3],[174,132,3,3],[199,133,1,2],[24,151,0,0],[30,171,0,0],[60,158,0,0],[62,145,0,0],[128,158,0,0],[135,148,0,0],[152,173,0,0],[155,153,0,0],[184,165,0,0],[184,151,0,0],[198,155,0,0],[201,145,0,0],[48,190,0,0],[113,190,0,0],[190,190,0,0]].

## Evidencia
15178 píxeles RGBA distintos; bbox alfa [20,28,202,174), una componente 8-conexa. Región fuente [76:132,80:140] exacta en destino [76:132,88:148]. Columnas x=28,60,128,152,184,198 conservan fondo opaco máximo y=169,158,157,173,166,155. No equivale a contacto físico. Cámara C 410×502 SHA 023249fe313d526406ce11180dd9e503e614f8aa3c2fef6b4145b0c1fe7b85bd; T01 F0 de atlas SHA fc9bc032bbf20670ad729c3ee5d5545cf5cacd4529302332425478fcea7cb426, escala 2, top-left 8,58; Hilandera (182,80) escala 1. Composición estática QA sin HUD real, sin animación ni verificación de ejecución.

| Archivo | Dimensiones | Bytes | SHA-256 | Drive |
|---|---|---:|---|---|
| hilandera-landing-compression-qa-v001.png | 224×192 | 39647 | 971a62f46a0ce1be32a58c535c243118644d451147bf5603896a13e5f6c94708 | [privado](https://drive.google.com/file/d/1b02c98zJZJPNEsi6n9l0ooz0uiY8deYC/view) |
| hilandera-landing-compression-comparativa-v001.png | 480×250 | 59818 | 6cbda1458bf02b484f5ddf421b88dd472b51c9df0273bcc7a6c834b10417c7f0 | [privado](https://drive.google.com/file/d/1gXNmlD0zg30mw9F5SYeVNqTMLoKL72A8/view) |
| hilandera-landing-compression-context-410x502-v001.png | 410×502 | 389593 | a21f10ed15912d0693faf2525b3c9cb2542de85b92cf879e317480f54bca0a25 | [privado](https://drive.google.com/file/d/190bfYgdOE8DTH362o0yp-s2-fkhC4U8I/view) |
| hilandera-landing-k0-context-410x502-v001.png | 410×502 | 389158 | 9a2df13d88a5d05cb453f3a8bce0e06cbd2888e5eca9fb8e91600440fbc43a9b | [privado](https://drive.google.com/file/d/1upVFZ4kFvYeHvc_-dk97B5JG1ZmDJguO/view) |

4/4 metadata remota SHA, bytes y carpeta coincidentes. No relectura binaria independiente de este lote en este corte. Technical PASS limitado; Visual Lock completo y percepción NOT_VERIFIED. Evidencias categoría test, role evidence, sin decisión de arte. RB08/RB07 revisar articulaciones y contacto; RB11 recibir y excluir de producción, aprobación ordinaria y runtime. Mantener #90 abierta. Maela: prueba generativa descartada por cambio de escala, orejas, peinado y vestuario, no publicación; Ivar #16/#18 asignadas RB11, no duplicar.
