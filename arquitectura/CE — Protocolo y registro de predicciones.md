---
tipo: registro
estado: borrador
version: 0.1.0
fecha_corte: 2026-11-12
procedencia: conversación
ambito: RAUVIA/cliente:Creativos Espacios
ruta: Signal
relacionado: ["[[00_Indice de expedientes]]", "[[FORGARYON — Reglas vigentes]]", "[[FORGARYON — Carga y estado]]", "[[Nota de verificación — catálogo CE]]", "[[AETHRYON OS — Calibración autocalibrable v0.4]]"]
tags: [forgaryon/calibracion, cliente/ce, registro/predicciones]
---

# CE — Protocolo y registro de predicciones

> **Esencial:** este registro guarda cada estimación de CE **antes** de conocer su costo real, separa los proyectos que se usan para calibrar de los que se reservan para validar, y mide el error aparte. No cambia ninguna fórmula de FORGARYON. Cualquier recalibración sigue el proceso de CLAUDE.md §7: versión nueva, conjunto de calibración separado, evaluación independiente y aprobación de Raúl.

## Por qué existe

La brecha «registro de predicciones antes de observar» sigue abierta en el [[00_Indice de expedientes|expediente de brechas]]. Sin este registro, una estimación que se parece a un caso anterior no puede distinguirse de una que acertó por casualidad. El [[FORGARYON — Carga y estado|estado de FORGARYON]] reporta cero proyectos reservados para validación.

## Protocolo

1. **Predicción fija.** Antes de conocer el costo real, se registra el precio calculado y su versión de entrada (`schema_version`, `profit_rate`). Un precio no se modifica después de emitido; si cambia, es una versión nueva.
2. **Separación de conjuntos.** Cada proyecto se marca como `calibracion` o `validacion` **al registrarlo**, nunca después de ver el resultado. Los de validación no se usan para ajustar nada.
3. **Costo real.** Se registra con fuente y fecha. Si no existe, queda `unknown`, no cero y no se estima.
4. **Error por separado.** Error = (predicción − real) / real, calculado solo cuando hay costo real. Se reporta por conjunto. No se promedia calibración con validación.
5. **Sin aprobación no hay cambios.** Un resultado de este registro no modifica las reglas vigentes de FORGARYON.

## Registro

Las predicciones están en las notas de origen. Aquí se listan para calibrar y validar; el precio se toma de la nota, no se recalcula.

| Proyecto (nota de origen) | Conjunto | Predicción | Costo real | Error | Estado |
|---|---|---|---|---|---|
| [[CE - Cafetería modular 20 ft - Alín Godínez - Estimación]] · proyecto CE-CAF20-001 · presupuesto comercial v0.6 (2026-10-30) | — | $321,321.53 con IVA | `unknown` (adquisición del contenedor pendiente) | — | sin costo real; **en espera de NDA** |
| [[CE - Cafetería modular 20 ft - Alín Godínez - Estimación]] · revalidación FORGARYON v1.8 (corte 2026-10-29, E3/REVIEW) | — | $332,984.04 con IVA, condicionado | `unknown` | — | sin costo real; **en espera de NDA** |
| [[CE - Cafetería modular 20 ft - Alín Godínez - Estimación]] · cotización posterior de Omar Pedraza (2026-11-05/06) | — | $303,205.47 con IVA | `unknown` | — | sin costo real; alcance distinto, no comparable directo |
| Oficina-bodega 20 ft con Spartan Containers (CE X SC) · dato de Raúl, sin documento de precio en la bóveda | — | ≈ $170,000 MXN (FORGARYON, según Raúl) | `unknown` | — | sin costo real; cierre pendiente (PEN-2026-013, 015, 016) |
| Oficina-bodega 20 ft con Spartan Containers · cotización de Omar Pedraza, dato de Raúl | — | ≈ $182,000 MXN | `unknown` | — | sin costo real; comparación de método pendiente de documento |
| [[2026-11-11 Cotización - Módulo Café 150 (kiosco de café, 1.70 × 1.50 m)]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-11 Cotización - Módulo Café v1.2 - CE para EspressoCDMX]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-11 Cotización enviada - CE-RETAILCAFE-001 v1.2 - EspressoCDMX]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-11 Estimación kiosco v0.9 - costos actualizados]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-10 Presupuesto preliminar - contenedor 20 pies con acabado alto]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-10 Estimación preliminar - data center en contenedor KSTAR 20 ft - reporte ejecutivo]] | — | ver nota | `unknown` | — | sin costo real |
| [[2026-11-12 Explosión de insumos v2 - Spartan Oficina y archivo 40HC]] | — | ver nota | `unknown` | — | sin costo real |

**Estado:** ningún proyecto tiene costo real registrado ni conjunto asignado. La columna «Conjunto» queda vacía a propósito hasta que Raúl decida cuáles reservar.

## Nota sobre el proyecto de Alín Godínez

- Aparece con tres nombres en la bóveda: «Salón de uñas en contenedor 20 pies» y «Coffee & Wine Bar | Fase 1» (Memoria, Catalyst), y «Beauty bar y coffee bar, contenedor 20 ft» (inventario de Outlook). Falta confirmar si son un solo proyecto de dos partes (estética y cafetería), como sugiere el contexto maestro.
- Cifra en Catalyst: $97,811 MXN en el Dashboard (2026-11-09). Es un importe de oportunidad, **no** una predicción de FORGARYON ni un costo.
- El expediente existe: [[CE - Cafetería modular 20 ft - Alín Godínez - Estimación]] (proyecto CE-CAF20-001). Tiene tres cifras distintas, y no son la misma predicción:
  1. **v0.6, 2026-10-30:** presupuesto comercial de $321,321.53 con IVA. Es la primera cifra emitida.
  2. **v1.8, revalidación de FORGARYON:** $332,984.04 con IVA, condicionado. Se calculó después de v0.6 con el corte de evidencia del 29 de octubre. No es una predicción previa a la observación; el orden importa para el protocolo.
  3. **Cotización posterior de Omar Pedraza (2026-11-05/06):** $303,205.47 con IVA. Incluye ventanas, barras exteriores, flete y maniobras que la línea base no tenía. Su alcance difiere, así que no se compara directo con las dos anteriores.
- **Costos reales:** ninguno. La adquisición del contenedor sigue pendiente y v1.8 usa $54,756 como costo supuesto, no observado.
- Comparación de alcances y margen (de cifras del expediente, no del motor): [[CE-CAF20-001 — Comparación de alcances y margen]]. Omar aplicó un 18 % cuya base falta confirmar; FORGARYON usa un recargo de 40 % sobre costo completo, equivalente a 28.57 % sobre la venta.
- Las cifras de v1.8 y v0.6 difieren en $11,662.51. La v0.6 tiene dos barras interiores; el modelo v1.8 calcula la barra frontal con 4.05 m, no 5.75 m. Esos puntos están en el expediente como pendientes de conciliar.
- **Restricción:** NDA enviado el 2026-11-11, sin firma. Hasta que lo firme no se le envía información. Este registro es interno: no se comparte con el cliente.
- Su uso como caso de calibración o validación requiere la decisión de Raúl; hoy no se asigna conjunto.

## Tipos de desviación

La calibración será iterativa y el factor humano cuenta. Cada desviación entre predicción y costo real se clasifica al registrarla, para no mezclar lo que se corrige con datos de lo que se corrige con el método:

- **Dato:** cantidad, precio o medida equivocados en la fuente.
- **Método:** aproximación o compensación entre rubros dentro del cálculo.
- **Humana:** error de captura, de versión o de criterio de una persona (incluido el de la cotización de un tercero).
- **Alcance:** los dos estimados cubren cosas distintas; no es error, es comparación no válida.
- **Omisión:** un rubro que existía en la obra y no estaba en el diseño ni en la estimación, y que apareció como costo no previsto. Es un error de la fuente de entrada, no del método ni de la comparación, y se registra con el nombre del diseño o del arquitecto que lo omitió. Es la que más pesa en la calibración, porque el motor no puede prever lo que no le entra.

## Fuentes de calibración que hoy existen

La [[FORGARYON — Carga y estado|calibración de FORGARYON]] usa dos cotizaciones históricas de Omar Pedraza: la del 16 de julio de 2026 (Coffee Shop Propuesta B) y la del 16 de octubre de 2026 (oficina en contenedor de 40 ft). El informe ATSA lo dice: «dos proyectos históricos disponibles, cero proyectos reservados para validación».

**Consecuencia:** esas dos cotizaciones no son una referencia independiente de su precisión. Si las usamos también para decidir si las cotizaciones de Omar son precisas, el resultado es circular. Para validar hace falta costo ejecutado o facturado, no el precio de otra cotización.

Una desviación de alcance no cuenta como error del motor. Una de método sí, y se corrige con una versión nueva, no con un ajuste sobre el caso.

## Cotizaciones del arquitecto anterior

Pendientes de ingesta. Raúl las entregará en otro momento. No se cargan hasta entonces, para que sus errores no metan ruido en la calibración. Cuando se carguen, cada omisión se registra como tipo «Omisión» con su fuente.

## Testimonio de Raúl sobre el uso de FORGARYON (2026-11-21)

**Declarado por Raúl (testimonio de valor, no validación):**
- FORGARYON es experimental y, a su juicio, **altamente eficiente para que el personal comercial elabore preliminares**.
- Comparados con la estimación del arquitecto, los preliminares **varían entre 5 % y 15 %**. Las mayores variaciones se deben, según Raúl, a **omisiones del arquitecto**.
- El arquitecto Omar Pedraza y el factor humano ayudan en la ingesta de datos para alimentar la calibración de AETHRYON/FORGARYON. Se seguirá refinando.

**Lo que dice la bóveda sobre esa afirmación:**
- **Pares con cifra documentada** (precio con IVA; la base de comparación es la cotización de Omar, no un costo real):

| Par | FORGARYON | Omar Pedraza | Diferencia | Sobre Omar |
|---|---:|---:|---:|---:|
| CE-CAF20-001, v0.6 | $321,321.53 | $303,205.47 | +$18,116.06 | +5.97 % |
| CE-CAF20-001, v1.8 (condicionado) | $332,984.04 | $303,205.47 | +$29,778.57 | +9.82 % |
| Spartan (dato de Raúl, sin documento) | ≈ $170,000 | ≈ $182,000 | −$12,000 | −6.59 % |

  Los tres valores caen dentro del rango de 5 % a 15 %, pero **son tres, no la serie completa que Raúl menciona**. El resto de comparaciones no está en la bóveda (`unknown`).
- **Variación entre dos estimaciones no es precisión.** Mide cuánto se parecen, no cuánto se acercan al costo real. Ningún proyecto tiene costo real (`unknown`).
- **Circularidad:** FORGARYON se calibró al inicio con aproximaciones apoyadas en cotizaciones de Omar (declarado por Raúl). Que hoy se parezcan puede reflejar esa calibración y no exactitud independiente. En CE-CAF20-001 el alcance de Omar era menor, así que la diferencia mezcla precio y alcance.
- **Omisiones del arquitecto:** es la explicación de Raúl. Solo se confirma por partida cuando hay desglose de ambas cotizaciones; en CE-CAF20-001 hay comparación de alcances: [[CE-CAF20-001 — Comparación de alcances y margen]]. Cada omisión confirmada se registra como tipo «Omisión» (ver arriba).
- **Eficiencia para el personal comercial:** no hay medición de tiempo ni de calidad en la bóveda. Queda como testimonio. Para volverla evidencia habría que registrar, por preliminar, el tiempo de elaboración y quién lo hizo.

**Qué significa (inferencia):** FORGARYON produce preliminares que, en los casos que tenemos, quedan cerca de una cotización humana. Eso es una señal útil y una hipótesis de trabajo, no una validación predictiva. Para subirla de categoría hacen falta costos reales, conjuntos de calibración y validación separados, y la serie completa de comparaciones.

**Qué se le sigue pidiendo a la ingesta de datos:** cotizaciones con desglose por partida, fechas, alcance y fuente; costos reales cuando existan; y las omisiones, nombradas. Nada de esto cambia fórmulas: un cambio de fórmula exige versión, conjunto de calibración, evaluación separada y aprobación metodológica (CLAUDE.md §7).

## Decisiones pendientes de Raúl

1. Qué proyectos van a `calibracion` y cuáles a `validacion`. Propuesta: reservar al menos un proyecto por tipo (kiosco, contenedor) para validación antes de usarlo.
2. De dónde sale el costo real: cierre de obra, factura o presupuesto aceptado.
3. Si el registro vive aquí o en `FORGARYON/DRAFT/CE_catalogo/`.

## Límites

- Esto es un protocolo y un registro vacío de resultados. No hay validación predictiva ni error medido.
- Las predicciones de cada nota no se extrajeron aquí; se marcaron «ver nota» para no transcribir cifras sin revisar.
- Obsidian no ejecuta FORGARYON. El cálculo real se registra desde el entorno de ejecución.
