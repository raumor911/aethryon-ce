---
tipo: motor
estado: borrador
version: 2.3.0
fecha_corte: 2026-11-06
fuente_url:
procedencia: iCloud
relacionado: ["[[FORGARYON — Carga y estado]]", "[[Interacción — AETHRYON y FORGARYON (AF-INTEROP)]]", "[[Interacción — Calibración ATSA]]", "[[Interacción — NEXARYON-CI y FORGARYON]]", "[[CLAUDE]]"]
tags: [aethryon/motor, forgaryon/reglas, forgaryon/comercial]
---

# FORGARYON — Reglas vigentes

**Qué es esta nota:** las reglas que aplican hoy, con su fuente y la versión que las gobierna. Resume los documentos de `FORGARYON/DRAFT/`; no sustituye sus fórmulas. Si hay diferencia, gana el documento de la versión indicada.

## Precedencia

Lo define el framework 2.0 y lo confirman las versiones 2.1 a 2.3:

1. Instrucciones y alcance autorizados por el cliente.
2. Especificación técnica confirmada.
3. Versión vigente del framework y política comercial autorizada.
4. Fuentes comparables y recetas seleccionadas.

Una fecha más reciente en Drive no vuelve vigente un precio. Si dos fuentes discrepan, se conservan ambas y se justifica la que se usa.

## Reglas comerciales (v2.1)

| Regla | Valor | Fuente |
|---|---|---|
| Base del recargo | Costo completo: directos + indirectos + financiamiento + reserva explícita | v2.1 §4 |
| Recargo | 40% sobre costo completo (`U = 0.40 × C`) | v2.1 §4 |
| Margen sobre venta | 28.5714%. No es lo mismo que el recargo | v2.1 §4 |
| Precio sin IVA | `1.40 × C` | v2.1 §4 |
| Comisión interna | Sobre la utilidad, mostrada aparte. No suma al precio de venta | v2.1 §2 y §4 |
| Entradas nuevas | `schema_version=2.1.0`, `profit_mode=markup`, `profit_rate=0.40`. Otro valor bloquea salvo excepción documentada | v2.1 §5 |
| Tarifa ya formada como precio | No se multiplica otra vez por 1.40 | v2.1 §5 |

## Reglas de presupuesto (v2.2)

- FORGARYON **siempre muestra el precio completo**, aunque supere el presupuesto del cliente. No ajusta costo ni recargo para que quepa.
- Bandas frente al presupuesto B: preliminar 0.85B–1.15B; cotización final 0.95B–1.05B.
- Un exceso sobre B en cotización final requiere aceptación explícita del cliente (`budget_overrun_approval`).
- Un precio por debajo de la banda activa revisión de integridad. Si el ahorro es válido, se conserva.
- Las bandas son reglas operativas, no evidencia de precisión.

## Reglas de cumplimiento (v2.3, M02C)

- M02C se ejecuta antes de cantidades y recetas. Su salida es una revisión trazable, **no** un dictamen, licencia ni certificado.
- Estados: `PASS` (evidencia y revisión registradas), `REVIEW` (permite E3 con pendientes), `BLOCKED` (requisito obligatorio fallido; no se publica total).
- Una opción descartada por requisito obligatorio no entra al comparativo comercial, aunque sea la más barata.
- Ausencia de evidencia = `pendiente`. Incumplimiento confirmado = bloquea la opción.

## Restricciones de calibración

- La reproducción de la cotización histórica de julio de 2026 (v2.1) está **aprobada solo para ese caso**. Un caso no es validación predictiva.
- La meta de error de 5% sigue **no validada** para proyectos nuevos (framework, v2.1 §6, v2.2 §1).
- La tasa de indirectos del caso histórico (4.929%) proviene solo de una partida (H01). No se generaliza.

## Conflicto documentado: Playbook v1.2 frente a v2.1

El playbook v1.2 (§7) propone una utilidad de **35% sobre CD+CI** y un modo secuencial. La versión 2.1 la reemplaza por **40% sobre costo completo**. El framework indica que v2 prevalece en los modos comerciales implementados, y el playbook mismo pide declarar si el recargo es sobre costo o margen sobre venta.

**Resolución vigente (decisión de Raúl, 2026-11-06):** 40% sobre costo completo, según v2.1. El playbook v1.2 se conserva como antecedente metodológico, no como regla activa.

## Hallazgo del código: comisión sin base declarada

El motor (`commercial.py`) usa `commission_basis = sale_grossup` cuando la entrada no declara la base. En ese modo la comisión se cobra **sobre la venta**, y el recargo efectivo sube por encima de 40%. La regla de v2.1 es que la comisión sale de la utilidad (`profit_internal`).

Prueba ejecutada en copia fuera de la bóveda (costo completo base, `profit_rate` 0.40, comisión 4%):

| Base de comisión | Recargo efectivo sobre costo | Comisión MXN |
|---|---|---|
| Sin declarar (`sale_grossup`) | **45.83%** | 106.58 |
| `profit_internal` (declarada) | **40.00%**, utilidad retenida 38.40% del costo | 29.23 |

`company_policy.json` deja la comisión en 0, así que hoy no altera precios. Pero si alguien fija una comisión sin declarar `commission_basis`, el precio sale mal según la política.

**Lo que se probó (copia en scratchpad, sin tocar el paquete):**
- Declarar `commission_basis: profit_internal` en `company_policy.json` **no cambia ningún cálculo**: el motor no lee ese archivo; es documental. Con el manifiesto actualizado, `doctor` PASS y 97 pruebas OK.
- Un guardia en `commercial.py` que rechace comisión mayor que cero en modo `markup` sin base declarada: bloquea el caso peligroso (estado BLOCKED) y da 40% cuando se declara `profit_internal`. Si el guardia se aplica a **todos** los modos, rompe `test_margin_commission`, que es un caso de margen legítimo; por eso debe limitarse a `markup`.
- Cambiar el default del motor a `profit_internal` es un cambio de método: requiere nueva versión y aprobación, según el propio paquete.

**Estado:** el guardia acotado a `markup` está en prototipo, no aplicado al paquete sellado. Aplicarlo implica una versión nueva con su manifiesto y aprobación de Raúl.

## Verificación ejecutada (2026-11-06, fuera de la bóveda)

| Paquete | Resultado |
|---|---|
| FORGARYON 2.3.1 (núcleo) | `doctor` PASS (54 archivos); 97 pruebas OK; replay histórico = $162,710.49 (estado E3) |
| ATSA 0.3.1 | 41 pruebas OK; `evaluate_atsa` y `evaluate_recalibration` corren; `held_out_validation_projects = 0` |
| Universal Deployment 0.2.0 | 37 pruebas OK; caso modular corre; conciliación de presupuesto PASS; acciones externas no autorizadas |
| Interoperabilidad AETHRYON 0.1.0 | 34 pruebas OK |
| SPEKTR 0.2.1 | 28 OK, 2 omitidas, 1 error: busca `examples/modular_project.json`, que no está en el paquete (defecto de empaquetado, no de cálculo) |
| SPEKTR 0.2.0 | 12 OK, 1 omitida, 1 error: el mismo fixture faltante |
| Recetario CE 0.1.1 | `qa_verificar.py` corre; 37 resultados QA, todos E3 y REVIEW; `production_ready = 0` |
| Recetario ingeniería 0.2.0 | 9 pruebas OK |

Los resultados no equivalen a validación predictiva ni a costos ejecutados. Un replay coincide con su referencia histórica; no demuestra que el motor prediga proyectos nuevos.

## Límites explícitos

- Obsidian no ejecuta los motores. Ningún precio de esta nota es una cotización.
- Las fórmulas no se recalibran sin nueva versión, conjunto de calibración separado y aprobación.
- No se usan tarifas históricas como precios vigentes sin actualizar insumos y registrar fuentes.
