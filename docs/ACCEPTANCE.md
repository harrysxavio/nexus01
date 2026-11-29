# Matriz de aceptación v0.3

| ID | Criterio | Evidencia requerida |
|---|---|---|
| D01 | Guía invisible; Raider autónomo, sin editor ni control directo | revisión de prólogo y decisiones |
| D02 | Dracónico, Oso, Liebre; 3 castas por raza; 9 arquetipos elegibles y múltiples instancias diferenciadas por combinación; 1 don forjado por IA y persistente, 4 armas | fichas, elección raza/casta y flujo onboarding aprobados |
| D03 | decisiones con efectos reales y rechazo comprensible | jugar piloto por al menos dos rutas |
| D04 | humor, tensión, sorpresa y consecuencia emocional sin sermón | lectura ciega y feedback de ambos/tercer Guía |
| D05 | encuentro sin taps repetidos; 1–3 decisiones propuestas | storyboard y prueba piloto |
| D06 | marco, logo, retrato, sprite y escena coherentes | aprobar hoja maestra de una raza y paleta |
| D07 | movimiento ambiental y contextual, saltar/reducir | demo + prueba placa |
| D08 | círculo sin restricción estructural a 2 | diseño de datos y escenarios 1/2/3/4 miembros |
| D09 | modo clásico completo y herramientas sin IA | prueba sin red y sin proveedor |
| D10 | ergonomía 88×88 min, 12 px separación, alternativas gesto | medir y probar 10 intentos por control/usuario, objetivo ≥95%, 0 acciones críticas involuntarias |
| D11 | ninguna pérdida por ausencia, reinicio o reproducción animada | pruebas recuperación y persistencia |
| D12 | secretos fuera de repo, audio opt-in y aislamiento por membresía | revisión seguridad y pruebas negativas |
| D13 | rendimiento de animación y consumo aceptables | medir fps, latencia, heap, batería, audio simultáneo en placa; umbrales finales después de baseline |
| D14 | hermano puede extender app | plantilla documentada y prueba por tercero |

| D15 | Wi-Fi prioritario, sincronización segura, modo offline y reanudación | prueba con tres dispositivos, red caída, reintentos y conflicto |
| D16 | Evolución determinista de personalidad sin farmeo ni culpa | vectores de eventos, límites, persistencia y dos rutas narrativas |
| D17 | BLE opcional no degrada Wi-Fi ni batería | prueba de aprovisionamiento/coexistencia; alternativa si falla |
| D18 | Pixel art detallado coherente y eficaz | hoja modelo, clip piloto y revisión a tamaño real |

| D19 | Casta cultural influye sin determinar moral ni bloquear armas; osos con correspondencias aprobadas | catálogo, pruebas de dos personajes con pasado distinto y revisión de UX |

| D20 | Nueve identidades y arcos, tres bases de movimiento, sin spoilers iniciales | fichas, piloto narrativo y comparación de variantes Ursak |
| D21 | Reutilización no degrada legibilidad ni memoria | medición 1–3 personajes y comparación capas/precomposición |
| D22 | IA recibe solo hechos ficticios autorizados | pruebas de privacidad, revelación y fallback clásico |

| D23 | Tres preguntas, azar semillado, nombres variables y múltiples instancias mismo arquetipo | pruebas reproducibilidad, colisiones y 3 pandas en círculo |
| D24 | Don creado exclusivamente por IA, validado y balanceado; modo offline explícito | pruebas esquema, whitelist, idempotencia, caída proveedor y oportunidades narrativas |
| D25 | Variación visual sin multiplicar poses, SD 32 GB validada | prueba paleta/insignia, montaje, lectura/audio concurrentes, retirada y recuperación |

| D26 | Preguntas autodeclaradas, influencia acotada y transparente | revisar textos, casos omisión, datos minimizados |
| D27 | Forja C ofrece preforjado IA o espera sin sustituir don | prueba desconexión, confirmación y reconexión |
| D28 | Mitología y magia coherentes en ambos modos; Guía invisible | piloto, revisión de secretos, alternativas sin don |

| D29 | Regiones independientes y pueblos NPC sin ampliar selector de raza | atlas, grafo, prueba de rutas alternativas y revisión de mapa sin spoilers |
| D30 | Piloto hermoso, épico y emocional sin moraleja impuesta | lectura y prueba de 3 rutas, observación, sin don y cooperación opcional |

| D31 | Prosa original, evocadora y accesible; voz individual | rúbrica VOICE_V010, lectura ciega y perfiles contrastantes |
| D32 | Libertad y consecuencias persistentes, sin elecciones falsas | probar exploración opcional, rutas A/B/C/D y retorno posterior, modo clásico/IA |
| D33 | Narración legible en pantalla, sin truncar ni ocultar decisiones | prototipo 410×502, retomar página y prueba física |

| D34 | Aritmética idéntica local/servidor y evolución sin duplicados | vectores design/v011/rules.json y pruebas de persistencia |
| D35 | Armas/dones aportan rutas sin bloquear saga; maestría sin farmeo | matriz 4 armas/8 efectos, recuperación, hitos y modo clásico |
| D36 | Agencia comprensible, inventario y crecimiento cualitativo | perfiles contrastantes, opciones viables, UI y feedback humano |

| D37 | Inventario tres categorías y autonomía de necesidades sin castigo por ausencia | rutas válidas/bloqueadas, sugerencia vs acción propia, 48h offline |
| D38 | Raider y Guía separados, poderes balanceados y ayuda externa | 3 perfiles, jefe/horda/escape/laberinto, coste, consentimiento y evento tardío |
| D39 | Raider acompaña herramientas sin afectar productividad ni privacidad | reloj, Pomodoro, grabación, pausa de batalla, SD/red/consumo |

Estado: todos pendientes de validación; documentación y demo no equivalen a aprobación. Puerta de desarrollo: propietario aprueba D01–D08 conceptualmente, UX y alcance; D10/D13 se completan en spike físico previo a producción.
