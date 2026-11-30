# Creativos Espacios — Biblioteca de recetas para FORGARYON

**Versión:** 0.1.1 · **Fecha de corte documental:** 2026-11-02 · **Estado:** DRAFT HISTÓRICO.  
**Prohibido utilizar directamente como orden de fabricación, compra o cotización al cliente.**

## Contenido

- `recetario_ce_v0_1_1.json`: registro canónico de 37 análisis de precios unitarios (APU), 343 renglones originales de recursos, 169 conceptos CE y 61 alertas de revisión.
- `CE_Recetario_Manufactura_FORGARYON_v0_1_1.xlsx`: libro de ingeniería para explorar APU, renglones de consumo, conciliación, alertas y pendientes. Reproduce sin edición los parámetros de `Recetas`.
- `recursos_originales.csv`: insumos, cuadrillas, maquinaria, tasas, factores, operadores y localizadores históricos.
- `apu_conciliacion.csv`: diferencia entre CD publicado, suma de recursos y salida FORGARYON.
- `conceptos_ce_pendientes.csv`: conceptos comerciales; no equivale automáticamente a 169 despieces validados.
- `alertas.csv`: alertas trazables, no correcciones silenciosas.
- `qa_native_inputs/APU-xxx.json`: 37 proyecciones al contrato nativo **FORGARYON 2.3.0**, solo para QA.
- `qa_native_results/APU-xxx.json`: ejecución real de los 37 casos, con `E3` y `M02C=REVIEW`.
- `fuente_original/CE_catalogo_cotizador_parametrico_v01.xlsx`: copia íntegra para cotejo, SHA-256 `e2e0cb4600bdbc5fb769edf5597c434915fbab9edfa152a68408e2bdd841cb1c`.
- `qa_verificar.py`: comprobación reproducible de estructura, fuente, cálculo y compuertas.

## Resultado

| Indicador | Resultado |
|---|---:|
| APU desglosados | 37 |
| Renglones de recursos históricos | 343 |
| Conceptos CE | 169 |
| Entradas 2.3.0 ejecutadas en QA | 37 |
| Entradas E3 / M02C REVIEW | 37 / 37 |
| APU no conciliados | 9 |
| Renglones sin código de recurso original | 16 |
| Grupos de códigos APU duplicados | 7 |
| Recetas aprobadas para producción | 0 |

### APU cuya suma de recursos no coincide con su costo directo impreso

El signo es **suma de recursos − costo directo del APU**, en MXN:

- APU-010: -23.34
- APU-014: 14.69
- APU-016: 259.50
- APU-017: -3.67
- APU-018: 22.95
- APU-019: 12.24
- APU-020: 12.24
- APU-029: 7.27
- APU-030: 15.80

Estas diferencias se conservan. En algunos casos también existen bases porcentuales inconsistentes en documentos de revisión. La biblioteca JSON toma el dato desde **Recetas** del libro fuente y no ajusta los importes para encajar con el APU.

### Advertencias críticas de procedencia

- `APU-036`: contradicción entre la descripción del interruptor y el insumo de minisplit en la fuente revisada.
- `APU-037`: requiere cotejar precio unitario y extensión del luminario con el libro de origen (valor 7,399 frente a 480 según auditoría documental). No resolver por inferencia.
- Las operaciones `*`, `/` y `Fijo` se preservan literalmente; división expresa el divisor del libro, no un rendimiento de taller verificado. Algunos `Fijo` ignoran factores distintos a uno.
- Los registros `%MO` se proyectan para QA como *allowances* sobre el costo de mano de obra de la receta, de acuerdo con el cálculo histórico. Debe comprobarse su base de aplicación si se cambian rendimientos.
- En los 37 ejemplos FORGARYON, las tasas de recursos se tratan como importes netos exclusivamente para conciliar aritmética; **no se ha demostrado su régimen fiscal ni su vigencia**. El valor `2023-02-21` proviene de la fecha interna documentada del libro, y no es un precio consultado hoy.
- La reproducción matemática **no equivale** a confiabilidad de insumos, viabilidad estructural, cumplimiento de normas o precisión predictiva.

## Flujo de aplicación previsto

1. **AETHRYON/VYRA** recopila requerimiento y evidencia de la obra.
2. **SPEKTR/AXON** fija composición, dimensiones, proceso y criterios de aceptación.
3. Se elige receta histórica por `APU-ID` y se genera una revisión técnica nueva: BOM, operaciones, cantidades, desperdicios, rendimientos de cuadrilla y equipo.
4. **Compras** confirma proveedores, precio neto/bruto, presentación, stock y flete para cada recurso.
5. **FORGARYON M02C** verifica aplicabilidad declarada, zona de material y evidencia técnica; un REVIEW mantiene estado E3, nunca se fuerza a PASS.
6. **FORGARYON M03–M07** cuantifica solo costos directos validados y aplica recargo CE 40% sobre costo completo en nuevas cotizaciones según política. No cargar dos veces los indirectos o la utilidad histórica.
7. Calidad y responsables técnicos verifican criterios para permitir propuesta final; fabricar requiere además aprobación de ingeniería y plan de inspección apropiado.

## Uso de los ejemplos

```bash
# Verifica la biblioteca y el registro de salidas. No requiere librerías externas.
python3 qa_verificar.py

# Usar el motor congelado FORGARYON 2.3.1 por separado.
python3 forgaryon_claude.py doctor

# El ejemplo APU-001 es un replay de QA; no tiene estatus de precio vigente.
python3 engine.py qa_native_inputs/APU-001.json --output verificacion_APU001.json
```

La carpeta del motor no está incluida ni modificada en esta entrega; los ejemplos nativos funcionan con la instalación íntegra de FORGARYON que se suministra por separado. El motor original de FORGARYON 2.3.1 fue comprobado en este análisis con `doctor: PASS` y **97/97 pruebas de regresión aprobadas**.

## Control de cambios

- 0.1.0: exploración y estructura inicial de recetas.
- **0.1.1**: preservación íntegra de tasas/factores originales, conciliación reproducible separada del costo APU, evidencia de 9 discrepancias, exportación JSON y 37 pruebas de interoperabilidad E3.

Las carpetas Drive de AETHRYON y FORGARYON originales no fueron modificadas por este paquete.
