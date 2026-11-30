# SPEKTR ↔ AETHRYON ↔ FORGARYON — Interoperabilidad 0.2.0

**Estado:** DRAFT experimental, 31-10-2026. **Fuente histórica de código:** `raumor911/ARKHE`, solo lectura. **Propietario de costos y planes:** FORGARYON Universal 0.2.0, sin alteraciones.

## Contenido

- `schemas/spektr-case.schema.json`: contrato de encargo genérico.
- `schemas/spektr-solution.schema.json`: propuesta LLM-neutral de STRATOS / AXON / MORPHO.
- `schemas/af-spektr-handoff.schema.json`: puente técnico al motor universal.
- `policies/policy.json`: políticas declarativas por dominio y compuertas (sin tarifas inventadas).
- `policies/provider-prompts.json`: reglas de extracción iguales para GPT y Claude.
- `spektr/core.py`: validación de trazabilidad, dimensiones `Decimal`, relaciones y compuertas.
- `spektr/model_adapter.py`: normalización JSON de modelos; no realiza solicitudes a API.
- `spektr/forgaryon_bridge.py`: puente de mapeo y llamada **al motor FORGARYON instalado** cuando exista un plan `FORGARYON-UQ-2.0.0` completo y apto.
- `cli.py`: validar o crear handoff; `tests/test_spektr.py`: pruebas.
- `examples/`: casos de arquitectura modular y software (sintéticos, bloqueados).

## Ejecución

```sh
python3 cli.py validate examples/modular_solution.json
python3 cli.py validate examples/software_solution.json
python3 cli.py handoff examples/modular_solution.json --mapping examples/modular_mapping.json
python3 -m unittest discover -s tests -v
```

Para ejecutar el motor integrado, debe estar instalado/importable el paquete **sin modificar** de `FORGARYON_Universal_Deployment_v0_2_0`. El plan FORGARYON completo debe proporcionarlo la propia cadena de estimación con evidencia, variables, precios, riesgos y tareas. El puente requiere que `review_verified=True` se establezca únicamente desde un host AETHRYON con aprobación auténtica verificada; el default es bloqueo. El CLI solo expone `--review-verified` para pruebas locales controladas, nunca para respuestas de modelos. El puente no genera cotizaciones a partir de una necesidad incompleta:

```sh
PYTHONPATH=../forgaryon_universal_v0_2_0:. python3 cli.py execute examples/modular_solution.json \
  --forgaryon-plan ../forgaryon_universal_v0_2_0/examples/modular_project.json \
  --mapping examples/modular_mapping.json
```

El último comando **devuelve bloqueo** para los casos de ejemplo porque no hay validación de los requisitos críticos; esto es correcto. La prueba unitaria `test_real_forgaryon_engine` usa datos sintéticos controlados para comprobar que la invocación del motor original devuelve cuantificación y plan operativo.

## Frontera de responsabilidades

El modelo (GPT/Claude) propone necesidades, requisitos, alternativas, trazabilidad e hipótesis. El núcleo Python valida sintaxis/semántica, relaciones y dimensionalidad. FORGARYON Universal calcula recursos físicos, humanos y digitales, CapEx/OpEx, escenarios y DAG operativo, con sus propias políticas y evidencias. AETHRYON decide rutas, compuertas y revisión. KYBERION observa y gestiona.

**No son equivalentes:** `handoff_eligible` y aprobación de diseño, autorización externa o presupuesto validado. Incluso un resultado de FORGARYON `quantify` no acredita precios vigentes o cumplimiento normativo. No se modifican repositorios ni motores originales.

## Correcciones frente a ARKHÉ

1. Sin dependencia de Gemini ni SDKs GPT/Claude en cálculos.
2. Sin claves API en variables `VITE_*` del frontend (este paquete no almacena credenciales).
3. Sin áreas por defecto de 12 m²; sin `estimated_investment` generado por LLM.
4. `unknown` es distinto de cero o ausencia; un dato crítico estimado bloquea.
5. Sin puntuaciones heurísticas de confianza normativa ni etiquetas de agente ficticias.
6. Hash canónico por revisión; no se sobrescriben resultados de auditoría.
7. Contratos versionados; separación de modelos y cálculo.
8. No incluye aún un motor de zonificación geométrica certificado. Se conserva MORPHO heredado solo como futura capa visual; estas pruebas no confirman cálculo espacial general.

## Alcance y limitaciones honestas

Este paquete es el **núcleo de interoperabilidad refactorizado y validado**, no un reemplazo integral de toda la aplicación ARKHÉ. No instala ni opera GPT/Claude; su interfaz portable acepta JSON estructurado producido por cualquiera de ellos. No verifica criptográficamente aprobación humana: AETHRYON debe aportar autorización auténtica desde el host. No altera formulas, archivo schema o política de FORGARYON Universal existente.
