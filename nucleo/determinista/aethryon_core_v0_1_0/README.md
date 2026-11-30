# AETHRYON — Núcleo determinista Python v0.1.0

Implementación de las fórmulas explícitas recuperadas de AETHRYON DRAFT v2 y playbooks especializados. Estado: software experimental, verificaciones aritméticas; sin certificación predictiva ni promoción metodológica del DRAFT.

## Uso inmediato

Python 3.9 o superior, biblioteca estándar, sin API, conexión, claves ni dependencias externas. Validado en CPython 3.9.6. Para reproducción byte a byte use la misma versión de Python y este paquete congelado.

Desde la carpeta descomprimida:

```sh
python3 -m unittest discover -s tests -v
python3 -m aethryon examples/control.json --output resultado.json
python3 verify_release.py
```

`examples/expected.json` contiene la salida exacta de referencia. El runner devuelve código 2 para entradas JSON o contrato de lote inválidos. Un fallo de cálculo en una tarea se registra y las otras tareas continúan.

## Garantía concreta de reproducibilidad

La misma entrada JSON canónica, fuentes congeladas, versión de código y runtime produce la misma salida canónica y huella SHA-256. Se probaron cinco repeticiones y procesos independientes con semillas de hash diferentes. No se utiliza aleatoriedad, hora actual, navegación ni generación de texto en los cálculos.

Las cifras decimales viajan como cadenas, por ejemplo `"0.25"`; los enteros pueden ser JSON numérico. Se rechazan floats binarios, NaN, infinito y claves duplicadas. Aritmética Decimal con 50 dígitos significativos y ROUND_HALF_EVEN, aislada del contexto externo. Los logaritmos y exponenciales tienen precisión finita explícita; no se promete exactitud simbólica infinita. No se redondea a dos decimales antes de clasificar SAS.

Esto reproduce el cálculo; no garantiza que distintos LLM asignen las mismas calificaciones, recuperen las mismas fuentes o produzcan la misma interpretación. Para comparar modelos congele el JSON de entrada y su expediente. Las fuentes congeladas son una referencia metodológica, no evidencia de mercado actual.

## API Python

```python
from aethryon import calculate
resultado = calculate("sas", {
    "sqs": 10, "oryon_level": 3, "momentum_real": 2,
    "nox": "1", "transmission": "2"
})
# status=calculated; sas="15"; critical_opacity=True; autorización=False
```

`calculate` es una calculadora pura: valida dominio numérico pero no la procedencia. Para trazabilidad y fecha de corte use `run` o la CLI. `mathcore` contiene funciones internas que deben llamarse mediante `calculate` para aplicar el contexto decimal fijo.

## Contrato de lote

El ejemplo `examples/control.json` es ejecutable. Campos obligatorios:

- `schema_version`: `1.0.0` (contrato de lote, distinto del contrato documental AETHRYON 2.0.0).
- `core_version`: `0.1.0`.
- `source_manifest_sha256`: SHA-256 de los bytes de `SOURCE_MANIFEST.json`.
- `evidence_cutoff`: fecha ISO-8601 con zona horaria explícita.
- `executor`: pasaporte del ejecutor que preparó las entradas. Registre lo desconocido como null.
- `evidence`: registros con `id`, `source_reference`, `source_group`, `causal_group`, `status`, `fact_date`, `publication_date` y `available_at`.
- `tasks`: objetos con `id`, `op`, `args`, `evidence_ids`; un ejemplo sintético puede usar `synthetic=true` y `assumptions` en lugar de referencias.

`estimated` exige método y supuestos. Fechas faltantes producen WAITING_DATA. Cualquier fecha factual, publicada o disponible posterior al corte produce EXCLUDED_AFTER_CUTOFF. Disputed produce BLOCKED_CONTRADICTION. Unknown y not_applicable en evidencia producen WAITING_DATA. Un null numérico obligatorio produce unknown; nunca cero. CFS es la única excepción de cobertura parcial publicada.

Cada resultado conserva id de tarea, operación y evidencia. La salida añade huellas de entrada, código y fuentes, contexto decimal y huella final. No inserta fechas variables. `external_action_authorized` siempre es false. Para crear una revisión conserve el JSON anterior y genere una entrada nueva; este paquete no incluye base de datos ni servicio de persistencia.

El validador no verifica que el contenido de una URL sea verdadero ni que el evaluador haya puntuado correctamente. La agrupación causal debe venir resuelta por el analista. Compartir un grupo no incrementa automáticamente el número de fuentes. No se implementa deduplicación semántica ni certificación de independencia.

## Contenido

- `aethryon/`: matemáticas, K8, controles de entrada y CLI.
- `tests/`: controles documentales, extremos, compuertas, fechas y repetición.
- `examples/`: entrada y salida congeladas.
- `COVERAGE.md`: fórmulas, interfaces y límites por motor.
- `DISCREPANCIAS.md`: discrepancias de ejemplos y convenciones explícitas.
- `SOURCE_MANIFEST.json` y `references/`: procedencia, versión/fecha del archivo y texto congelado.
- `VALIDATION.md`, `validation.json`: resultados efectivos de las pruebas.
- `SHA256SUMS.json`, `verify_release.py`: integridad de entrega.

`prepare_release.py` es una herramienta para mantenedores: regenera el manifiesto y la entrada sintética. No se ejecuta para reproducir la versión entregada. Cambiar fuentes, fórmulas, convenciones o pesos exige una nueva versión, nuevas salidas de referencia y regresión.
