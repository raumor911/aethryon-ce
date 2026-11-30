# FORGARYON Universal · Cuantificación y plan operativo 0.2.0

29 de octubre de 2026 · DRAFT experimental · Contrato compuesto `FORGARYON-UQ-2.0.0`.

Implementa la cuantificación universal solicitada y su ampliación operativa: recursos físicos, humanos y digitales; CapEx/OpEx; recurrencias; ensamblajes; contingencias paramétricas; tres escenarios; y un DAG de tareas tipificado por dominio. El cálculo y la planificación se reproducen desde los mismos inputs, código, políticas y versión de Python.

**No requiere API, base de datos ni paquetes de terceros para ejecutarse.** Probado con CPython 3.9.6. La cuantificación utiliza fracciones exactas desde strings decimales, sin floats monetarios. El módulo de despliegue genera acciones tipadas; no publica sitios ni ejecuta comandos externos.

## Archivos principales

| Archivo | Responsabilidad |
|---|---|
| `execution-plan.schema.json` | Contrato estricto de recursos, escenarios y `deployment_plan` por dominio |
| `forgaryon/universal_engine.py` | Validación, proyección financiera, cálculo y plan compuesto |
| `forgaryon/deployment_engine.py` | DAG, artefactos, tareas, horas relativas y conciliación presupuestal |
| `forgaryon/resource_model.py` | Clases PhysicalResource, HumanTimeResource y DigitalResource |
| `forgaryon/deployment_profiles.py` | Cuatro perfiles y 16 acciones permitidas, versión 1.0.0 |
| `forgaryon/_quantification_v1/` | Núcleo universal financiero 0.1.0 congelado y sus pruebas |
| `examples/modular_project.json` | Ingeniería modular: prefabricación → logística → montaje → puesta en servicio |
| `examples/saas_business.json` | Idea de negocio/SaaS RAUVIA WEB: validación → setup → lanzamiento → operación |
| `deployment_example.json` | Caso técnico RAUVIA WEB: Build → Deploy Vercel preview → Verify |
| `examples/civil_works.json` | Control adicional de construcción tradicional |
| `ADR-001-*.md`, `ADR-002-*.md` | Decisiones sobre universalidad y separación del despliegue |
| `reports/` | Logs, contraste del esquema y resultados efectivos de verificación |

Los archivos Python descargados individualmente deben conservar sus imports y estructura. El ZIP completo es la unidad ejecutable y contiene todas las dependencias locales.

## Ejecutar y reproducir

Desde la carpeta descomprimida:

```sh
python3 core_engine.py deployment_example.json --output resultado-tecnico-r1.json
python3 -m forgaryon.universal_engine examples/modular_project.json --output resultado-modular-r1.json
python3 core_engine.py examples/saas_business.json --output resultado-saas-r1.json
python3 -m unittest discover -s tests -v
```

Se rechaza sobrescribir un resultado existente. Código 0 significa cálculo y planificación completados; código 2 indica bloqueo con `result=null`. La opción `--sequential` reproduce los tres escenarios sin trabajadores concurrentes, con idéntico resultado canónico. Para verificar la integridad de los archivos, usar `python3 verify_release.py`.

```python
from pathlib import Path
from forgaryon.universal_engine import quantify, load_json
from forgaryon.deployment_engine import generate_deployment

plan = load_json(Path('deployment_example.json').read_text(encoding='utf-8'))
result = quantify(plan)
costs = result['quantification']['scenarios']['base']['totals']
steps = result['deployment_execution_plan']['tasks']
# También puede regenerarse el plan a partir del resultado financiero vinculado:
deployment = generate_deployment(plan, result['quantification'])
```

## Cómo se genera el resultado

1. **Validar el contrato.** Los objetos están cerrados a campos desconocidos. Se comprueban tipos, fechas, evidencia y compatibilidad entre naturaleza, modalidad y subtipo de recurso.
2. **Proyectar las finanzas.** Se retiran únicamente los ejes descriptivos nuevos y `deployment_plan`, conservando recursos, precios, riesgo, tiempo y ensamblajes. La proyección tiene versión y SHA-256.
3. **Cuantificar de hojas a raíz.** El núcleo financiero resuelve el DAG, multiplica cantidades y precios normalizados, aplica contingencia una sola vez y genera cargos CapEx/OpEx por mes. Los tres escenarios usan valores declarados, sin aleatoriedad.
4. **Construir dependencias operativas.** Se aplican las barreras de fase del perfil, se añaden dependencias explícitas y se valida la disponibilidad causal y el tipo de cada artefacto.
5. **Conciliar tareas y costos.** Cada hoja financiera tiene exactamente una tarea propietaria. Los totales por tarea deben sumar los totales del proyecto en cada escenario. La duración no se convierte automáticamente en nuevas horas facturables.
6. **Emitir el expediente.** La salida contiene catálogo de recursos tipados, finanzas, secuencia, tareas, parámetros, presupuestos vinculados, artefactos, limitaciones y hashes de reproducción.

`deployment_plan` es la entrada; `deployment_execution_plan` es la salida. No son dos fuentes independientes que deban mantenerse sincronizadas manualmente.

## Dominios y acciones

| Dominio | Fases del perfil |
|---|---|
| Construcción | Planeación, compras, preparación, obra, inspección, entrega |
| Modular | Diseño opcional, prefabricación, logística, ensamblaje, puesta en servicio |
| Negocio | Validación, setup, lanzamiento, operación; admite acciones digitales dentro de setup/lanzamiento |
| TI | Build, Deploy, Verify |

El dominio primario gobierna la secuencia; los recursos mantienen tipos cruzados. Un negocio puede utilizar horas de consultoría, tokens y servidores. Una obra puede contener materiales, equipos y servicios humanos. El catálogo de acciones es extensible mediante nuevas versiones de esquema, perfil y pruebas; no se ejecuta código libre propuesto por un LLM.

Cada tarea declara fase, duración decimal, dependencias, acción y parámetros cerrados, artefacto de entrada/salida, partidas vinculadas y tratamiento de costo. El motor emite capacidades necesarias del host y estado `NOT_EXECUTED`. Verificar una URL o montar un módulo exige después que un adaptador autorizado ejecute y documente la acción real.

## Reglas financieras y temporales conservadas

Tipo de recurso, CapEx/OpEx y calendario son ejes distintos. Una licencia puede ser OpEx anual; una compra periódica de equipo puede declararse CapEx. Son categorías presupuestales aportadas por el analista, no un dictamen contable.

Cada recurrencia factura por adelantado cada 1 o 12 meses dentro de un horizonte mensual explícito, sin prorrateo diario. Una anualidad iniciada en 0 se cobra en 0 y 12 si el horizonte contiene 13 meses. Las operaciones recurrentes del plan son marcadores de activación; sus costos siguen el calendario financiero y no se comprimen a la duración de la tarea.

La reserva usa una política versionada: `tasa = min(tope, suma de tasas por dimensión/nivel)`; `reserva = base × tasa`. Un dato desconocido o sin mapa no se imputa como cero. Los porcentajes incluidos son ilustrativos, no calibraciones de AETHRYON ni probabilidades de éxito. No hay conversión automática de SAS/NOX a dinero.

La aritmética interna es racional exacta. Se redondean base y contingencia por separado, por cargo agregado de una hoja y un mes, a los decimales de moneda declarados, con HALF_EVEN. Los totales suman ese libro; la auditoría conserva las fracciones previas al redondeo. Los escenarios son sensibilidades de inputs, no percentiles ni predicciones.

## Resultados de referencia sintéticos

| Caso | Optimista MXN | Base MXN | Estrés MXN |
|---|---:|---:|---:|
| Modular | 119,800.00 | 138,100.00 | 229,550.00 |
| SaaS RAUVIA WEB | 55,900.00 | 75,950.00 | 103,250.00 |
| Despliegue técnico RAUVIA WEB | 51,900.00 | 67,950.00 | 91,250.00 |

Son costos de fixtures, sin IVA ni utilidad, no cotizaciones vigentes. Las referencias `fixture://` son identificadores de prueba. El ejemplo técnico declara Vercel preview como proveedor de una acción pendiente; no corresponde a una publicación real.

## Compatibilidad, rigor y límites

La versión 0.2.0 amplía el núcleo universal 0.1.0 sin editar sus fórmulas. Los archivos financieros originales se verifican por hash y mediante regresión. El esquema compuesto tiene un namespace nuevo y no se envía directamente al motor físico 2.3 ni al antiguo puente de coordinación. Los archivos históricos de FORGARYON OS v2 permanecen preservados.

El resultado universal es costo; la capa comercial CE conserva sus reglas propias, incluido el 40% de recargo cuando corresponda. El adaptador futuro debe evitar volver a agregar la contingencia y conservar las compuertas técnicas específicas del dominio. No se implementan aquí IVA, ingresos, rentabilidad, mercado, FX, depreciación, permisos o certificaciones de ingeniería.

El aislamiento es lógico: módulos puros de cálculo, sin comandos ni llamadas de red. No es una sandbox para ejecutar código no confiable. Las horas del DAG son relativas y consideran solo precedencias; no hay calendario laboral, disponibilidad de cuadrillas ni nivelación de recursos. Los mismos inputs pueden reproducir un plan consistente aunque sus supuestos de partida requieran revisión.

Límites explícitos: 10,000 nodos financieros, 1,200 meses, 200,000 cargos agregados, 4,096 bits por fracción; 10,000 tareas operativas y 200,000 dependencias efectivas. Se rechazan excesos y ciclos, sin truncar resultados. Se prueban ensamblajes de 1,500 niveles y un DAG operativo de 1,203 tareas.

El validador interno implementa únicamente los keywords usados por estos esquemas y rechaza keywords no soportados. Se contrasta con el metaesquema Draft 2020-12 y la biblioteca independiente `jsonschema`; `requirements-qa.txt` solo es necesario para repetir ese contraste. El núcleo funciona con la biblioteca estándar.

La reproducibilidad es concreta: misma entrada canónica, código/esquemas/perfiles congelados y runtime documentado producen los mismos bytes y hashes. El hash no autentica fuentes ni aprobaciones. No se incorporan hora actual, resultados de navegación ni razonamiento interno de un LLM al cálculo.

Referencias técnicas: [JSON Schema 2020-12](https://json-schema.org/draft/2020-12/json-schema-core), [fracciones exactas de Python](https://docs.python.org/3/library/fractions.html), [validador independiente](https://python-jsonschema.readthedocs.io/en/stable/validate/). Las políticas económicas y de dominio se declaran como decisiones de diseño y datos, no como conclusiones de esas referencias.
