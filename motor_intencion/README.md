---
tipo: motor
estado: propuesta
version: 0.1.0
fecha_corte: 2026-11-09
procedencia: conversación
ambito: RAUVIA/interno
relacionado: ["[[Estrategia de contenido RAUVIA]]", "[[RAUVIA 11 - Seguimiento y revisión diciembre]]", "[[Observación Google SERP noviembre 2026]]", "[[12 - Matriz editorial noviembre]]", "[[Playbook geo_generative_prompt — RAUVIA V1]]"]
tags: [rauvia/motor, rauvia/intencion, rauvia/icp]
---

# Motor de intercepción de intenciones · RAUVIA

> **Esencial:** el motor cruza las intenciones que buscan las personas (matriz de noviembre y banco GEO), las piezas que las atienden, lo observado en Google y las necesidades validadas de cada ICP. Produce salidas de cobertura y huecos. No ejecuta búsquedas, no consulta asistentes de IA y no publica nada.

## Qué contiene

| Archivo | Qué es |
|---|---|
| `motor_intencion.py` | Script en Python estándar. Lee un tenant y escribe las salidas. |
| `tenants/RAUVIA/config.json` | Reglas del tenant: tipos de intención, madurez, reglas de cobertura, compuerta provisional y exclusiones. |
| `tenants/RAUVIA/icp_necesidades.json` | Dolor, síntomas, qué compra cada ICP y su fuente (líneas del documento validado). |
| `tenants/RAUVIA/intenciones.csv` | 37 intenciones: 13 de la matriz, 16 del banco GEO core y 8 controles de entidad. |
| `tenants/RAUVIA/piezas.csv` | 13 piezas de noviembre con estado al 9/11 y su fuente. |
| `tenants/RAUVIA/observaciones_google_2026-11-09.csv` | Barrido manual del 9/11 (páginas 1–3, 30 resultados orgánicos por consulta). |
| `tenants/RAUVIA/fuentes.csv` | Registro de fuentes con su tipo de evidencia. Lo que no está en la bóveda queda como U. |
| `tenants/RAUVIA/salidas/` | Resultados generados: cruce, cobertura por ICP, huecos y validación. |
| `nuevo_tenant.py` | Añadido el 2026-11-10. Crea el tenant vacío de un cliente y registra su línea base. No sobrescribe; rechaza ISEM. |
| `analizador_procesos.py` | Añadido el 2026-11-10. Analiza registros de eventos de `tenants/<T>/procesos/`. Especificación: [[AETHRYON OS — Analizador de procesos v0.1]]. Probado solo con `casos/caso-02-proceso-sintetico/`. |
| `propagacion_montecarlo.py` · `test_propagacion_montecarlo.py` | Añadido el 2026-11-14. Propaga la incertidumbre de SAS, CIV, TYCHE y convergencia con priors para insumos `unknown`; salida como ESCENARIO (p5–p50–p95), solo lectura, en sombra. Especificación: [[AETHRYON OS — Propagación Monte Carlo de SAS, CIV y TYCHE v0.1]]. 25 pruebas con datos sintéticos; sin datos reales. |
| `telemetria_uso.py` · `test_telemetria_uso.py` | Añadido el 2026-11-14. Hook `Stop` (`.claude/settings.json`): al terminar cada turno de Claude Code agrega una fila a `telemetria/uso_por_turno.csv` con tokens (entrada nueva, caché de creación, caché de lectura, salida), modelo, skill, MCP y carpeta tocada. Solo métricas, sin contenido; deduplica por solicitud; nunca bloquea (errores a `telemetria/errores.log`). 12 pruebas sintéticas. **No cubre GPT/Hermes (`unknown`). El transcript no registra todo: el costo total del arnés, cuando existe, es el dato autoritativo.** Sin tabla de precios todavía. |
| `benchmark_montecarlo.py` | Wrapper local exploratorio v0.1.1 para RIE/CIV/Convergencia y global de benchmark de sitio. No equivale al propagador oficial ni modifica NOX_E/NOX_V. Corridas, entradas, salidas y manifest bajo `tenants/RAUVIA/salidas/benchmark_MC-*`; ver [[2026-11-14 — Benchmark competitivo de sitios RAUVIAWEB y Creativos Espacios v0.1]]. No calibrado; scores editoriales, etiqueta ESCENARIO_PRELIMINAR. |

## Fuente incorporada: Search Console (2026-11-09)

Las exportaciones están en `tenants/RAUVIA/gsc/2026-11-09/`. El motor genera `salidas/senal_gsc.md` con consultas, páginas, impresiones por clase y la lectura de la señal. La clasificación de consultas (`clasificacion_consultas.csv`) es manual (I) y debe revisarse.

Lectura de esa fecha: 410 impresiones y 8 clics. Solo 178 impresiones se ven por consulta; las 232 restantes no tienen consulta visible. Ninguna consulta de la matriz aparece literalmente.

## Cómo se ejecuta

En Terminal, dentro de la carpeta de esta nota:

```bash
python3 motor_intencion.py --tenant RAUVIA
```

El script no requiere instalar nada. Regenera todo en `tenants/RAUVIA/salidas/`. Las salidas son de solo lectura: se cambian los datos de origen y se vuelve a ejecutar.

## Reglas de cobertura

1. Un control de entidad no cuenta para visibilidad ni para cobertura.
2. Una intención sin pieza asociada es un hueco editorial.
3. Una pieza no publicada cubre la intención solo en el plan.
4. Una pieza publicada con RAUVIA en los resultados revisados queda visible; sin RAUVIA, queda publicada pero no visible en esas páginas.
5. Una pieza publicada sin observación queda U, no cero.
6. Las tasas GEO son U hasta que existan ejecuciones válidas.

## Separación por tenant

El motor trabaja con un tenant a la vez. Cada tenant vive en `tenants/<NOMBRE>/`. No se mezclan datos entre tenants.

**Actualización 2026-11-10.** Raúl autorizó el tenant de Creativos Espacios: existe `tenants/CE/`, creado vacío con `nuevo_tenant.py` (estructura de RAUVIA, sin datos). Sigue sin haber datos de Creativos Espacios en este motor. Para un cliente nuevo:

```bash
python3 nuevo_tenant.py --tenant ID --nombre "Nombre" --ruta "fragmento de ruta" --simular
```

Cada tenant de cliente declara en `config.json` (`rutas_ambito`) qué rutas de la bóveda son suyas; el buscador las muestra solo con `--tenant ID`. La memoria de un cliente sin tenant no la ve ningún tenant. Los cálculos de intención, referencia, tríada, autocalibración y calibración se detienen con error en un tenant sin datos.

**Productos y procesos.** Cada tenant puede tener `productos/<ID>/producto.json` y `procesos/<proceso>/`. El primero es RAUVIAWEB en el tenant RAUVIA: [[RAUVIAWEB — Producto y pipeline v0.1.0]].

## Qué no hace (y por qué)

- No corre búsquedas ni consultas GEO. Eso requiere encargo explícito y su propio registro.
- No publica, no programa ni modifica el CMS.
- No decide por Raúl. Las salidas son propuestas. Las decisiones D01–D10 siguen pendientes.
- No calcula demanda ni causalidad. Una posición en Google no prueba que la pieza la causó.
- No incluye nombres de prospectos, clientes ni pacientes.

## Pendientes

1. Confirmar que la matriz JSON de `RAUVIA-Content-Work` existe y coincide con la tabla de la bóveda (F10 está en U).
2. Recuperar la bitácora primaria del barrido del 9/11 con URL completa de los dos resultados.
3. Conciliar que la matriz tiene 13 piezas de blog institucional. El texto de GPT menciona 12; hay que aclarar la diferencia.
4. Verificar el estado real de WordPress para las cinco programadas (hoy reportado en el expediente).
5. Conectar las fuentes de Search Console y contactos cuando se autoricen (ver salidas de huecos).
6. Calibrar la compuerta provisional en enero y febrero con datos reales.

## Decisiones de Raúl necesarias

- Confirmar si la línea médica queda fuera del mapa (D03) o entra como estrato separado.
- Aprobar el uso del sensor de GPT como propuesta de diseño (config.json, F07).
- Autorizar la primera repetición del barrido de Google para diciembre.

[[Estrategia de contenido RAUVIA]] · [[RAUVIA 11 - Seguimiento y revisión diciembre]]

## Calibración en sombra (v0.1)

- `calibracion.py`: lee hipótesis, preliminares, resultados, referencias y relaciones. Escribe `salidas/calibracion.md` y `salidas/propuestas.md`. No cambia `ajuste/`.
- Ejecutar: `python3 calibracion.py --tenant RAUVIA`.
- Especificación: [[Especificación autocalibrable v0.1]].
- Un cambio entra en producción solo con una fila aprobada en `tenants/RAUVIA/ajuste/aprobaciones.csv`.

Primer ciclo (2026-11-09): 3 preliminares registrados y pendientes, 6 hipótesis abiertas, 20 priors uniformes sin observaciones, 2 de 13 consultas con RAUVIA en SERP (intervalo de Wilson 95%: 0.04 a 0.42).

## Autocalibración v0.4

- `calculo_triada.py`: TYCHE, NOX de vitrina, NPE, ELYTHERION y CARS por ICP.
- `aethryon_autocal.py`: incertidumbre por Monte Carlo, sensibilidad, agrupamiento parcial, campeón contra retador y deriva.
- `indicadores_aethryon.json`: registro de 17 indicadores con su método de calibración.
- Documento maestro: [[AETHRYON OS — Calibración autocalibrable v0.4]].

## Autocalibración por enlaces v0.5

- `enlaces.json`: qué fuente alimenta qué cálculo y qué indicador.
- `autocal_enlaces.py`: detecta cambios en las fuentes, pregunta y registra la decisión. Sin decisión no se recalcula.
- Bitácoras por tenant: `ajuste/detonadores.csv`, `ajuste/decisiones.csv`, `ajuste/manifiesto.json`.
- Documento: [[AETHRYON OS — Autocalibración por enlaces v0.5]].

## Motor de búsqueda e ingesta v0.1

- `aethryon_buscar.py`: `indexar`, `buscar`, `plan`, `ingestar`, `paquete`, `estado`.
- Índice en `indice.nosync/` (no se sincroniza; se regenera con `indexar`).
- Por tenant: `evidencia/web.jsonl`, `colas/`, `busqueda/planes/`, `busqueda/metricas_recursos.csv`.
- Skills en `.claude/skills/aethryon-*`.
- Documento: [[AETHRYON OS — Motor de búsqueda e ingesta v0.1]].
