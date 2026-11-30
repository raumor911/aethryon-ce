# AETHRYON ↔ FORGARYON · Interoperabilidad v0.1.0

29 de octubre de 2026 · Anexo experimental de escritorio y ejecución local.

La entrega conecta **AETHRYON DRAFT v2 / Python 0.1.0** y **FORGARYON Python 2.3.0 / adaptador 2.3.1** mediante un contrato validado y un puente Python ejecutable. Ambos núcleos se incluyen congelados, sin modificar sus fórmulas. No requiere claves, red ni dependencias de terceros. Python 3.9 o posterior; pruebas realizadas con CPython 3.9.6.

## Empezar

Desde la carpeta descomprimida:

```sh
python3 -m bridge --verify
python3 -m unittest discover -s tests -v
python3 -m bridge examples/request.json --output resultado-r1.json
```

La salida del ejemplo es **REVIEW**, con presupuesto provisional **E3**, M02C pendiente y cuatro revisiones semánticas pendientes. Es una simulación con precios históricos, nunca una oferta vigente. El comando termina con código 0 cuando existe un cálculo utilizable para revisión; código 2 significa error, bloqueo o espera de datos. `ok=true` no significa autorización ni cotización final.

`examples/expected.json` contiene la salida exacta del ejemplo para el Python documentado. `examples/request-reserve.json` demuestra una reserva explícita. La CLI crea archivos de forma exclusiva y rechaza sobrescribir una salida existente. Use una ruta nueva para cada revisión. La función `execute` no escribe archivos; la aplicación que la invoque debe guardar entrada y salida.

## Contenido y orden de lectura

1. `docs/ARQUITECTURA.md`: responsabilidades, contrato, compuertas y matemáticas del traspaso.
2. `docs/AETHRYON_ANEXO_INTEROPERABILIDAD_v0_1_0.md`: cambios de AETHRYON y precedencia.
3. `docs/FORGARYON_ANEXO_INTEROPERABILIDAD_v0_1_0.md`: cambios de FORGARYON y compatibilidad.
4. `docs/adr/`: decisiones, consecuencias y límites.
5. `docs/OPERACION_Y_MODELOS.md`: prompts, integración del host y selección de modelos.
6. `schemas/`: contrato de entrada, plan de ejecución y resultado.
7. `bridge/`: validación, ejecución aislada y despacho local de herramientas.
8. `vendor/`: distribuciones originales obtenidas de Drive; se ejecutan sin parches.
9. `reports/`: resultados efectivos de las verificaciones y conciliación.

Los dos ZIP por framework contienen el mismo motor compartido y documentos de ambos lados. Su `LEER_PRIMERO.md` identifica el framework de entrada. No deben instalarse dos implementaciones divergentes: ambas distribuciones usan el mismo `LOCK.json` y contrato.

## Uso desde Python

```python
from pathlib import Path
from bridge.runtime import execute, loads, dispatch

request = loads(Path('examples/request.json').read_text(encoding='utf-8'))
result = execute(request)
# Alternativa para un host que recibe llamadas a herramientas:
envelope = dispatch('framework_interop_execute', {
    'request_json': Path('examples/request.json').read_text(encoding='utf-8')
})
```

`dispatch` devuelve errores estructurados; `execute` lanza excepciones ante un contrato inválido. No se admite una herramienta de shell ni rutas de módulos elegidas por el LLM. Los procesos hijos usan rutas fijas, `-I` y un límite de 20 segundos por motor; esto aísla importaciones y contexto decimal, **no constituye una sandbox para código no confiable**.

## Alcance comprobable

Reproducibilidad: misma entrada canónica, paquete congelado y versión de Python → misma salida canónica y SHA-256. El resultado registra también la versión real de Python. Una versión distinta debe superar regresión antes de compararse. No hay hora actual, números aleatorios ni inferencia LLM en los cálculos del puente.

Se ejecutaron 34 pruebas nuevas, 53 del núcleo AETHRYON y 97 de FORGARYON. Se preservan el cálculo nativo y las compuertas. Esto no demuestra precisión predictiva, autenticidad de evidencia, validez de las calificaciones del LLM ni equivalencia entre modelos.

No se implementa en esta entrega un cliente de API, bucle conversacional, servidor web/MCP ni despliegue. Se entrega la herramienta y su contrato para el host; no hay una conexión de producción oculta. El handoff M10 identifica la salida interna y su hash; no ejecuta el renderer ni genera documentos para el cliente.

## Versionado

Puente `0.1.0`; contrato `1.0.0`; política `AF-INTEROP-0.1.0`. No renumeran los engines originales. `build_contracts.py` y `build_release.py` son herramientas de mantenimiento: no se ejecutan para reproducir una entrega publicada. Regenerar el lock exige una nueva revisión, pruebas y nuevo paquete. El manifiesto acredita integridad frente al paquete recibido, no firma del editor.
