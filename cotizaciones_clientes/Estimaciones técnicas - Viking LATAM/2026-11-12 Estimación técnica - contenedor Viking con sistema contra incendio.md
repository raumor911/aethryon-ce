---
tipo: expediente
estado: superada
sucesora: "[[2026-11-12 Estimación técnica v11 - contenedor Viking (un módulo y dos módulos)]]"
version: 0.1.0
fecha_corte: 2026-11-12
fuente_url:
procedencia: conversación
ambito: unknown
relacionado: ["[[Interacción — AETHRYON y FORGARYON (AF-INTEROP)]]", "[[FORGARYON — Reglas vigentes]]", "[[FORGARYON — Carga y estado]]", "[[Creativos Espacios — Protocolo de cotización para clientes]]"]
tags: [expediente, estimacion, forgaryon, viking]
---

# Estimación técnica: contenedor Viking con sistema contra incendio

> **Esencial:** estimación **interna y provisional**. No es cotización, no es precio de CE y no autoriza envío ni compra. Las cifras de la cotización N'ORDEN son del proveedor y no están validadas. FORGARYON no puede dar total con el alcance completo porque el sistema contra incendio no está cotizado.

## Objetivo
Saber si la cotización de N'ORDEN cubre el alcance del plano Viking y cuánto costaría con la política de FORGARYON (40% sobre costo completo).

## Alcance
- **Incluido en la cotización N'ORDEN (conceptos A–H):** corte del contenedor en dos partes, adecuación de marco, marco estructural, ajuste de techo, corte de paredes para vanos, refuerzo de vanos PTR 2×2, pintura, maniobras en taller.
- **Visible en el plano y no cotizado:** sistema contra incendio (dos cilindros, tuberías, boquillas, panel de control y detectores).
- **No definido:** cristal o paneles de vanos, instalaciones eléctricas, piso, aislamiento.

## Evidencia

| Tipo | Contenido | Fuente |
|---|---|---|
| Hecho | Dimensiones del plano: 3.00 × 2.44 × 2.59 m; módulo 0.99 m; ventanas 1.14 × 1.61 m; tramo 2.06 m; alturas 0.79 y 1.46 m | Plano Viking, PDF de 1 página |
| Hecho | Plano marcado "PRELIMINAR · NO VÁLIDO PARA FABRICACIÓN" | Plano Viking |
| Hecho | Total N'ORDEN: directo $53,710.00; admón 28% $15,038.80; subtotal $68,748.80; IVA $10,999.81; total $79,748.61. Aritmética verificada | Captura de cotización N'ORDEN |
| Hecho | Política: 40% sobre costo completo; IVA 16%; precio mostrado completo | [[FORGARYON — Reglas vigentes]] |
| Inferencia | Las cantidades de N'ORDEN son el alcance base; el plano no trae longitudes de corte | Comparación plano vs cotización |
| Supuesto | Costo directo de CE = costo directo de N'ORDEN ($53,710). **Es un proxy, no un costo de CE** | Escenario de trabajo |
| Supuesto | Indirectos 5%: tasa histórica del catálogo (APU, método "indirectos 5%"); una sola partida la sostiene | [[FORGARYON — Reglas vigentes]] |
| Desconocido | Costo directo real de CE por línea A–H | — |
| Desconocido | Si el sistema contra incendio lo suministra Viking por separado | — |
| Desconocido | Vigencia de precios del catálogo CE (marcados "histórico; actualizar") | — |

## Método
1. Alcance tomado de N'ORDEN y contrastado contra el plano.
2. Entrada FORGARYON `2.3.0`: una línea por concepto, cantidad manual, precio de evidencia `E_NORD` con `match: exact` (descripción del proveedor), IVA 16%, indirectos 5%, utilidad 40%, comisión 0.
3. Ejecución del motor en copia fuera de la bóveda, con `python3 -I`. `doctor` PASS (54 archivos).
4. Dos escenarios: con el sistema contra incendio requerido y sin él.

## Resultados

**Escenario 1: con sistema contra incendio requerido**
- Estado: **BLOCKED**. Sin total.
- Motivo: `missing scope coverage VK-FIRE`. El motor no muestra totales parciales.
- Compliance M02C: REVIEW.

**Escenario 2: sin sistema contra incendio (alcance estructural)**
- Estado: **E3** (provisional; no cotización firme). Compliance M02C: REVIEW.

| Concepto | Escenario 2 (proxy) | N'ORDEN |
|---|---:|---:|
| Costo directo | $53,710.00 | $53,710.00 |
| Indirectos 5% | $2,685.50 | — |
| Costo completo | $56,395.50 | — |
| Precio sin IVA | **$78,953.70** | $68,748.80 |
| IVA 16% | $12,632.59 | $10,999.81 |
| Total con IVA | $91,586.29 | $79,748.61 |

**Diferencia:** N'ORDEN queda $10,204.90 (12.9%) por debajo del escenario. Con indirectos 0%, el precio de FORGARYON sería $75,194.00 y N'ORDEN quedaría 8.6% por debajo.

**Punto de equilibrio:** $68,748.80 ÷ 1.40 = **$49,106.29** de costo completo. Si el costo completo de CE supera ese monto, N'ORDEN cobra menos que el 40% de CE; si es menor, cobra más.

## Sensibilidad
- Costo directo de CE −10%: depende del desglose real (no calculado).
- Indirectos 0% / 5%: ver resultados.
- No se calcularon escenarios de riesgo ni financiamiento: `unknown`, no cero.

## Compuertas y revisiones
- M02C: REVIEW en ambos escenarios. No es dictamen ni licencia.
- Precisión: **no validada** para proyectos nuevos (un solo caso histórico de calibración).
- Revisión: autorrevisión de Claude (principio 9). No hay revisión independiente.

## Decisión
Pendiente de Raúl. Ninguna cotización se envía ni se firma con estos números.

## Siguiente acción
1. Obtener costo directo real de CE para A–H (materiales, mano de obra, equipo, grúa).
2. Confirmar con Viking si el sistema contra incendio es suyo o nuestro.
3. Pedir longitudes de corte y vanos en un plano no preliminar.
4. Volver a correr FORGARYON con esos datos.

## Aprendizaje
- Una cotización de proveedor sirve como proxy de costo, pero no como precio de CE. Debe declararse.
- FORGARYON bloquea cuando falta un concepto del alcance, en lugar de dar un total parcial. Es el comportamiento correcto.
- El plano preliminar no tiene cotas de corte. Sin ellas, las cantidades no se verifican.

## Archivos de este expediente
- Entradas y salidas del motor: [[FORGARYON/in_fire.json]], [[FORGARYON/out_fire.json]], [[FORGARYON/in_nofire.json]], [[FORGARYON/out_nofire.json]].
- Generador de entradas (scratchpad, no es parte de la bóveda): `scratchpad/forgaryon/viking/build.py`.

## Corrección 2026-11-12: precio con datos propios de CE

La versión anterior de esta nota usaba el costo directo de N'ORDEN como proxy del costo de CE. **Ese cálculo no es el precio de CE** y se descarta como resultado. Lo que sigue usa precios del catálogo CE (APU-001 y APU-002). Las cantidades salen del alcance del proyecto; el plano no trae longitudes de corte.

**Corrida completa (8 conceptos, sin sistema contra incendio):** estado **BLOCKED**, sin total.
- `equivalence not approved`: PTR 3×2 (APU-002) usado como equivalente de PTR 3×3 y 2×2 sin aprobación de equivalencia.
- Sin precio CE: C (marco de estructura, requiere kg), D (ajuste de techo), G (pintura, requiere m² de superficie), H (maniobras; el catálogo solo tiene precios de venta, no costo directo).

**Corrida parcial (solo A y E, para ver el comportamiento del motor; no es precio):**

| Concepto | Cantidad | Costo directo CE |
|---|---:|---:|
| A. Corte en dos partes (perímetro transversal 2×(2.44+2.59) = 10.06 ML, supuesto) | 10.06 ML | $2,686.18 |
| E. Corte de paredes para vanos (cantidad del alcance) | 22 ML | $5,874.34 |
| **Subtotal directo parcial** | | **$8,560.52** |

Con la política de FORGARYON, ese subtotal daría $12,583.96 sin IVA. Es solo 2 de 8 conceptos.

Archivos de esta corrección: `FORGARYON/in_ce_full.json`, `FORGARYON/out_ce_full.json`, `FORGARYON/in_ce_subset.json`, `FORGARYON/out_ce_subset.json`.

**Para obtener precio total de CE faltan:** aprobación de equivalencia para PTR (o precio exacto de PTR 3×3 y 2×2), kg de estructura para C, costo directo de D, m² de pintura para G y costo directo de maniobras para H.

## Actualización v3 (2026-11-12): subtotal con contenedor, maniobra y anclaje

Datos informados por Raúl en chat (sin comprobante): contenedor $39,900; maniobra ~$1,600. Se agrega la estructura de anclaje del tramo de 0.99 m.

**Corrida v3 (sin sistema contra incendio; sin C, D y G):** estado **E3**, con total **parcial**.

| Concepto | Cantidad | Costo directo | Fuente del precio |
|---|---:|---:|---|
| A. Corte en dos partes (perímetro transversal 2×(2.44+2.59)) | 10.06 ML | $2,686.18 | APU-001 CE |
| B. Adecuación de marco PTR 3×3 (equivalente PTR 3×2) | 12 ML | $3,480.22 | APU-002 CE, **equivalencia no aprobada** |
| E. Corte de paredes para vanos | 22 ML | $5,874.34 | APU-001 CE |
| F. Refuerzo para vanos PTR 2×2 (equivalente PTR 3×2) | 22 ML | $6,380.40 | APU-002 CE, **equivalencia no aprobada** |
| I. Estructura de anclaje 0.99 m (arista de caja 4×0.99 + 4×2.44 + 4×2.59 = 24.08 ML) | 24.08 ML | $6,983.64 | APU-002 CE, **equivalencia no aprobada** |
| J. Contenedor 20 ft | 1 | $39,900.00 | Dato de Raúl |
| H. Maniobra | 1 | $1,600.00 | Dato de Raúl |
| **Costo directo** | | **$66,904.78** | |
| Indirectos 5% | | $3,345.24 | Tasa histórica del catálogo |
| **Costo completo** | | **$70,250.02** | |
| **Precio sin IVA (40% sobre costo completo)** | | **$98,350.03** | |
| IVA 16% | | $15,736.00 | |
| **Total con IVA** | | **$114,086.03** | |

**Qué no incluye este total**
- **C** (marco para estructura), **D** (ajuste de techo) y **G** (pintura): sin costo CE. No se cuentan como cero; el total queda incompleto por ellos.
- Sistema contra incendio: lo pone el cliente.

**Supuestos a revisar**
- La equivalencia de PTR 3×2 para B, F e I **no está aprobada**. El motor la acepta solo porque se marcó como supuesto de estimación. Sin aprobación, la corrida es bloqueada por el propio motor.
- La longitud de anclaje (24.08 ML) es un supuesto de caja completa. Si solo se ancla la mitad, el precio baja unos $5,150 sin IVA.
- El contenedor y la maniobra son datos de Raúl; el 40% se aplica sobre ellos según la política.

Archivos: `FORGARYON/in_ce_v3.json`, `FORGARYON/out_ce_v3.json`.

## Actualización v4 (2026-11-12): soldadura al contenedor y pintura de la estructura PTR

- **C (marco para estructura)** queda cubierto por **I** (estructura PTR de anclaje, 24.08 ML). No se cuenta dos veces.
- **K. Soldadura de conexión en sitio** (10.06 ML = perímetro 2×(2.44+2.59), supuesto). Costo derivado de las filas de APU-002: mano de obra $35.18, planta de soldar $125, electrodo $13.20 y auxiliares $3.87, total **$177.25/ML**. Excluye el PTR. Como APU-002 ya incluye soldadura en taller, esta línea agrega solo la unión en sitio.
- **M. Pintura de la estructura PTR**: 24.08 ML × 0.254 m²/ML = 6.12 m². Costo APU-029 recalculado **$246.82/m²** (cardeado, primario, dos manos). El CD fuente de APU-029 es $239.55 y está marcado "revisar CD fuente"; se usa el recalculado por ser mayor.

**Corrida v4 (sin sistema contra incendio; sin D y G):** estado **E3**, total **parcial**.

| Concepto | Costo directo |
|---|---:|
| Subtotal v3 (A, B, E, F, I, J, H) | $66,904.78 |
| K. Soldadura de conexión en sitio (10.06 ML × $177.25) | $1,783.17 |
| M. Pintura de estructura PTR (6.12 m² × $246.82) | $1,509.60 |
| **Costo directo** | **$70,197.55** |
| Indirectos 5% | $3,509.88 |
| Costo completo | $73,707.43 |
| **Precio sin IVA (40%)** | **$103,190.40** |
| IVA 16% | $16,510.46 |
| **Total con IVA** | **$119,700.86** |

**Pendientes:** D (ajuste de techo) y G (pintura del contenedor, si aplica además de la estructura PTR). Equivalencias PTR 3×2 (B, F, I) y soldadura K siguen **no aprobadas**; el motor acepta la corrida solo con esa marca de supuesto.

Archivos: `FORGARYON/in_ce_v4.json`, `FORGARYON/out_ce_v4.json`.

## Actualización v5 (2026-11-12): alcance cerrado, sin ajuste de techo

- **C (marco para estructura):** cubierto por I (estructura PTR).
- **D (ajuste de techo):** **no se realiza**; excluido, no es un pendiente.
- **G (pintura):** se aplica al contenedor y a la estructura PTR. Se separa en **M** (PTR, 6.12 m²) y **N** (contenedor, 42.82 m²).
- **N. Pintura exterior del contenedor:** caja 3.00 × 2.44 × 2.59 m, área total exterior 2×(3.00×2.44 + 3.00×2.59 + 2.44×2.59) = 42.82 m². Supuesto: se pinta toda la caja exterior, sin descontar vanos. Costo $246.82/m² (APU-029 recalculado).

**Corrida v5 (sin sistema contra incendio; alcance cerrado):** estado **E3**.

| Concepto | Costo directo |
|---|---:|
| Subtotal v4 (A–K, M, J, H) | $70,197.55 |
| N. Pintura exterior del contenedor (42.82 m² × $246.82) | $10,568.64 |
| **Costo directo** | **$80,766.19** |
| Indirectos 5% | $4,038.31 |
| Costo completo | $84,804.50 |
| **Precio sin IVA (40%)** | **$118,726.30** |
| IVA 16% | $18,996.21 |
| **Total con IVA** | **$137,722.51** |

**Sensibilidad de N:** si solo se pinta la mitad de la caja, el precio baja unos $7,400 sin IVA.

**Lo que sigue abierto:** la aprobación de equivalencias PTR (B, F, I) y de la soldadura derivada (K) y la confirmación del área de pintura N. Sin esas aprobaciones, la cifra es estimación interna, no cotización firme.

Archivos: `FORGARYON/in_ce_v5.json`, `FORGARYON/out_ce_v5.json`.

## Actualización v6 (2026-11-12): vanos descontados

Confirmado por Raúl: los vanos del plano (1.14 × 1.61 m y 2.06 × 1.46 m) son los que se realizan. Corte de vanos y refuerzo se quedan en **22 ML** (E y F).

- **N. Pintura exterior del contenedor:** 42.82 m² − 4.84 m² de vanos = **37.98 m²** (antes 42.82 m²).

**Corrida v6 (sin sistema contra incendio; alcance cerrado):** estado **E3**.

| Concepto | Costo directo |
|---|---:|
| Subtotal v5 con N a 42.82 m² | $80,766.19 |
| Descuento de vanos en N (4.84 m² × $246.82) | −$1,194.59 |
| **Costo directo** | **$79,571.60** |
| Indirectos 5% | $3,978.58 |
| Costo completo | $83,550.18 |
| **Precio sin IVA (40%)** | **$116,970.25** |
| IVA 16% | $18,715.24 |
| **Total con IVA** | **$135,685.49** |

Pendientes de aprobación: equivalencias PTR (B, F, I), soldadura derivada (K). Archivos: `FORGARYON/in_ce_v6.json`, `FORGARYON/out_ce_v6.json`.

## Actualización v7 (2026-11-12): dos módulos de un contenedor

Confirmado por Raúl: son **dos módulos** y salen **de un solo contenedor**. Cada módulo es 3.00 × 2.44 × 2.59 m (un contenedor de 20 ft mide 6.06 m; se corta en dos tramos de 3.00 m).

**Por módulo (duplicado):** B, E, F, I, K, M, N. Se asume que cada módulo tiene su vano de 22 ML, su extensión de 0.99 m con PTR, soldadura de unión, pintura de estructura y pintura exterior (37.98 m² por módulo).
**Una sola vez (por contenedor):** A (corte en dos partes), J (contenedor 20 ft), H (maniobra). Supuesto: una maniobra para los dos módulos.

**Corrida v7 (sin sistema contra incendio):** estado **E3**.

| Concepto | Cantidad total (2 módulos) | Costo directo |
|---|---:|---:|
| A. Corte en dos partes | 10.06 ML | $2,686.18 |
| B. Marco PTR 3×3 (equivalente) | 24 ML | $6,960.44 |
| E. Corte de paredes para vanos | 44 ML | $11,748.68 |
| F. Refuerzo de vanos (equivalente) | 44 ML | $12,760.80 |
| I. Estructura PTR de anclaje | 48.16 ML | $13,967.28 |
| J. Contenedor 20 ft | 1 | $39,900.00 |
| H. Maniobra | 1 | $1,600.00 |
| K. Soldadura de unión (equivalente) | 20.12 ML | $3,566.34 |
| M. Pintura de estructura PTR | 12.23 m² | $3,019.19 |
| N. Pintura exterior de contenedor (dos cajas) | 75.96 m² | $18,748.10 |
| **Costo directo** | | **$114,957.01** |
| Indirectos 5% | | $5,747.85 |
| Costo completo | | $120,704.86 |
| **Precio sin IVA (40%)** | | **$168,986.80** |
| IVA 16% | | $27,037.89 |
| **Total con IVA** | | **$196,024.69** |

Precio por módulo (mitad del conjunto, sin contar el contenedor una sola vez): **≈ $84,500 sin IVA**; la cifra exacta depende de cómo se reparta el contenedor y la maniobra.

Pendientes: equivalencias PTR (B, F, I, K) sin aprobar; confirmar si la maniobra es una o dos. Archivos: `FORGARYON/in_ce_v7.json`, `FORGARYON/out_ce_v7.json`.

## Actualización v8 (2026-11-12): sin maniobra

Decisión de Raúl: la maniobra ($1,600) sale de esta estimación y pasa a **logística**. No es un costo cero: queda fuera de este precio.

**Corrida v8 (dos módulos, sin maniobra, sin sistema contra incendio):** estado **E3**.

| Concepto | Monto |
|---|---:|
| Costo directo | $113,357.01 |
| Indirectos 5% | $5,667.85 |
| Costo completo | $119,024.86 |
| **Precio sin IVA (40%)** | **$166,634.80** |
| IVA 16% | $26,661.57 |
| **Total con IVA** | **$193,296.37** |

Archivos: `FORGARYON/in_ce_v8.json`, `FORGARYON/out_ce_v8.json`.

## Actualización v9 (2026-11-12): un módulo (versión para cotización)

Decisión de Raúl: la cotización es para **un solo módulo**. El contenedor 20 ft y el corte en dos partes se asignan **50%** a este módulo (supuesto; confirmar reparto si el segundo módulo es de otro cliente). Maniobra fuera (logística).

**Corrida v9 (un módulo, sin sistema contra incendio):** estado **E3**.

| Concepto | Costo directo |
|---|---:|
| A. Corte en dos partes (50%) | $1,343.09 |
| B. Marco PTR 3×3 (equivalente) | $3,480.22 |
| E. Corte de paredes para vanos | $5,874.34 |
| F. Refuerzo de vanos (equivalente) | $6,380.40 |
| I. Estructura PTR de anclaje | $6,983.64 |
| J. Contenedor 20 ft (50%) | $19,950.00 |
| K. Soldadura de unión (equivalente) | $1,783.17 |
| M. Pintura estructura PTR | $1,509.60 |
| N. Pintura exterior de caja (37.98 m²) | $9,374.05 |
| **Costo directo** | **$56,678.51** |
| Indirectos 5% | $2,833.93 |
| Costo completo | $59,512.44 |
| **Precio sin IVA (40%)** | **$83,317.41** |
| IVA 16% | $13,330.79 |
| **Total con IVA** | **$96,648.20** |

**Rubros de la cotización (cierran con el subtotal):** Contenedor $29,326.50 + Estructura PTR y anclaje $18,003.13 + Aberturas $18,014.47 + Corte $1,974.34 + Acabados $15,998.97 = **$83,317.41**.

Archivos: `FORGARYON/in_ce_v9.json`, `FORGARYON/out_ce_v9.json`.

## Actualización v10 (2026-11-12): contenedor a precio sin recargo

Confirmado por Raúl: el contenedor de **$39,900** ya incluye la utilidad de CE. No se le aplica indirectos ni utilidad otra vez. Esto es el caso de "tarifa ya formada como precio" de [[FORGARYON — Reglas vigentes]].

El motor no admite líneas sin recargo (exige costo directo), así que el contenedor se suma **fuera del motor**, al precio de venta. El resto de la estimación se calcula igual. Este cálculo no es un resultado del motor; se registra como ajuste manual, pendiente de que se incorpore como método.

| Escenario | Base con recargo (directo sin contenedor) | Contenedor (precio) | Precio sin IVA | IVA 16% | Total con IVA |
|---|---:|---:|---:|---:|---:|
| Dos módulos (v8) | $73,457.01 | $39,900.00 | **$147,881.80** | $23,661.09 | **$171,542.89** |
| Un módulo (v9, contenedor 50%) | $36,728.51 | $19,950.00 | **$73,940.92** | $11,830.55 | **$85,771.47** |

Cambio frente a versiones anteriores: dos módulos baja $18,753.00 sin IVA; un módulo baja $9,376.49 sin IVA. Todo lo demás (corte, estructura, soldadura, pintura, vanos) queda igual.

Pendientes: equivalencias PTR (B, F, I, K) sin aprobar; contenedor a precio sin recargo requiere tu aprobación para quedar como regla.

## Memoria técnica: reglas de uso para estimaciones nuevas
- Un proxy (precio de proveedor, histórico o de otro proyecto) se declara como proxy en `evidence` y en la nota. Nunca se presenta como costo de CE.
- Un dato faltante se deja `unknown` (sin precio). El motor bloquea; no se rellena con cero.
- Un concepto sin precio exacto no se marca `exact`. Se usa `equivalent` solo con aprobación documentada.
- Precios del catálogo `Histórico; actualizar` no son vigentes sin revisión.
