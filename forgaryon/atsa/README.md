# Segunda calibración ATSA — AETHRYON / FORGARYON 0.3.1

Fuente: cotización de Cliente histórico A, 16 octubre 2026, oficina/archivo en contenedor de 40 ft. El PDF original se conserva en evidence/ y su hash en el perfil.

| Comprobación | Resultado MXN |
|---|---:|
| Total histórico con IVA | 266,986.11 |
| Transferencia sin reajuste del perfil Coffee B | 270727.21 |
| Reproducción con perfil ATSA | 266986.10 |
| Diferencia conservada | -0.01 |
| Máximo residuo por partida sin IVA | 0.01 |
| Suma de partidas impresas sin IVA | 230,160.46 |
| Resumen impreso sin IVA | 230,160.44 |
| Escenario separado con recargo CE 40%, con IVA | 342084.32 |

El escenario CE es una simulación con costos históricos, sin actualización de precios ni reserva documentada. No es una oferta ni el resultado a ajustar contra el precio de el cliente histórico. Recargo 40% sobre costo completo no equivale a margen de venta del 40%.

El reajuste sustituye el traslado de la tasa de Coffee B por la razón 152.87/2906.18 de H01 ATSA. También reconoce utilidad 8% en AA01 y cancelería. No fuerza los centavos: el modelo deja -0.01 y la fuente ya tiene 0.02 de diferencia entre suma de partidas y resumen.

El resultado interoperable es REVIEW, no elegible para emisión final. Se ejecutaron ambos núcleos congelados y se repitió cada resultado comprobando igualdad. Las puntuaciones SAS son controles asumidos; no se declara calibrada la evaluación semántica. Las cuatro revisiones continúan pendientes.

Pendientes concretos: puerta del resumen 1x1 m frente a dimensiones del desglose; título sin acabado en muros frente a descripción con acabados; cantidades/precios unitarios redondeados; resumen con agrupaciones distintas. Los totales directos impresos por partida se usan sin reconstruir decimales ocultos.

## Ejecutar

Desde esta carpeta, Python 3.9 o posterior:

```sh
python3 evaluate_atsa.py
python3 evaluate_recalibration.py
python3 -m unittest discover -s tests -v
```

`evaluate_atsa.py` regenera archivos de evidencia; conservar una copia antes de modificar entradas. Paquete original del puente: `interop/upstream/framework_interop_v0_1_0`. Ejecutar allí `python3 -m bridge --verify` y `python3 -m unittest discover -s tests -v`.

## Archivos

- `execution-plan.schema.json`, `calibration-context.schema.json`: contratos universales.
- `forgaryon/calibration_engine.py`: validación y aplicación contextual; cuatro dominios.
- `examples/atsa_replay_input.json`, `atsa_calibration_context.json`: perfil histórico ATSA.
- `evidence/atsa_*`: solicitud, resultados, comparación CSV y evaluación.
- `docs/ADR-003-CALIBRACION-INTEROPERABILIDAD.md`: decisión y flujo operativo modular.
- `evidence/tests-calibration.txt`: 41 pruebas de calibración.

Los ejemplos de construcción, TI y negocio continúan siendo sintéticos. Dos proyectos históricos disponibles, cero proyectos reservados para validación predictiva. No se han validado rendimientos, consumos ni costos ejecutados.
