# SPEKTR — Especificación detallada de agentes STRATOS, AXON y MORPHO
**Código:** SPEKTR-AGENTS-SPEC-002 | **Versión:** 0.2.1 | **Fecha:** 31/10/2026 | **Estado:** DRAFT experimental
**Marco:** AETHRYON OS v2 · Motor SPEKTR · Interoperabilidad FORGARYON Universal 0.2.0 · GPT / Claude neutrales

## 0. Criterios de precedencia y naturaleza de la actualización
La arquitectura de tres agentes y los módulos metodológicos se sustentan en «SPEKTR diseño» y «ARKHÉ — Diseño Técnico SPEKTR V2»; la propuesta de dos agentes CONTEXT/SYSTEMS procede del «Documento Maestro SPEKTR | ARKHÉ» y se conserva como antecedente, no se confunde con tres ejecutores independientes ya operativos. El código histórico ARKHÉ utiliza una única llamada Gemini y un resultado conjunto; no demuestra separación operacional de agentes.
**Esta v0.2.1 añade:** tres definiciones JSON versionadas, tres contratos JSON Schema de etapa, instrucciones neutrales a GPT/Claude, validaciones semánticas Python, casos sintéticos modular/software y pruebas. **No añade:** conectores de API, extracción OCR/visión, motor geométrico certificado, dimensionamiento normativo universal, aprobación humana autenticada ni ejecución de FORGARYON sin compuertas.
**Normas:** las referencias heredadas a 35 requerimientos particulares R1–R5 no incluyen un catálogo completo verificable en las fuentes consultadas; por tanto se preservan los cinco ejes como taxonomía y se deja el catálogo normativo para un adaptador versionado con fuente, jurisdicción y fecha. Un parámetro «normativo» no se deduce de plausibilidad.
**Separación de responsabilidades:** AETHRYON ORCHESTRATOR selecciona ruta y registra compuertas; VYRA valida evidencia; SPEKTR prepara diseño de capacidades; Python verifica contratos, relaciones y matemática técnica implementada; FORGARYON es la única fuente de verdad para costo, CapEx/OpEx, escenarios, recursos y DAG operativo; KYBERION observa; OBSIDIUM comunica.

## 1. Contrato común de ejecución independiente del modelo
Los agentes proponen y devuelven exclusivamente JSON `SPEKTR-STAGE-0.2.1`, uno por etapa. El mensaje contiene `agent_id`, `case_id`, `revision`, `domain`, `stage_status`, `input_refs`, `model_provenance` y `payload` propio. Ninguna respuesta de GPT o Claude es tratada como evidencia por su origen, ni la estructura JSON por sí sola verifica que el contenido sea correcto.
`stage_status` solo admite `proposed`, `requires_review`, `blocked`; los datos usan `known`, `estimated`, `unknown`, `not_applicable`. Un estado `known` requiere evidencia verificable; `estimated` no se promociona a observado. Los decimales técnicos son **strings** y se operan en Python `Decimal`. Los nombres y referencias de IDs permanecen estables entre etapas. Cada cambio semántico se guarda como una nueva revisión.
Cada agente debe recibir una configuración de proveedor registrada y un conjunto inmutable de fuentes. Las versiones de modelos, cut-off de evidencia, prompt, adaptador y hashes pertenecen al pasaporte del host; no se inventan metadatos si la API no los suministra.
**Contrato maestro preexistente:** SPEKTR-CASE-0.2.0 → SPEKTR-STAGE-0.2.1×3 → validación semántica → ensamblado revisado de SPEKTR-SOLUTION-0.2.0 → compuertas AETHRYON → AF-SPEKTR-HANDOFF-0.2.0 → FORGARYON-UQ-2.0.0. El ensamblador automático de etapas al contrato maestro está **pendiente**; no se presenta como componente implementado.

## 2. STRATOS — Context & Requirements Intelligence — Inteligencia de necesidades y causalidad
**Misión**: Convertir solicitud, contexto y evidencia en definición verificable del problema y expediente de necesidades, sin diseñar aún componentes ni presupuestar.
**Alcance metodológico heredado:** ARKHÉ método de Sánchez: Bloques 1–2; 6 medios, sociograma causa→efecto→objetivo y 5 ejes de alcance; Documento maestro CONTEXT (heredado) se reconcilia con STRATOS; no equivale a ejecución migrada.
**Entrada obligatoria:** case_id, domain, objective, site_or_environment, evidence_cutoff, evidence_refs, constraints, source evidence dossiers.
**Consumidores:** AXON, AETHRYON_REVIEW.

### Procedimiento de transformación
1. **ST-01 — Control de ingesta:** Inventariar archivos, fecha/corte, fuente, capacidad de lectura, contradicciones y procedencia; no presuponer OCR/visión.
2. **ST-02 — Mapa de interesados y actividad:** Identificar actor, rol, necesidad, frecuencia de uso, proceso actual, impactos y criterios de éxito; origen en evidencia.
3. **ST-03 — Seis medios contextuales:** Arquitectura: humano, económico, físico/climático, tecnológico, político/regulatorio y urbano. Otros dominios usan taxonomy de policies/policy.json, sin simular ámbitos inaplicables.
4. **ST-04 — Sociograma causal:** Causa observada/inferida → efecto actual/proyectado → objetivo medible/observable, separado por IDs, procedencia y estado.
5. **ST-05 — Declaración de alcance:** Cinco ejes heredados: ubicación/entorno, función, tecnología/construcción, percepción/impacto humano y flexibilidad/evolución; adaptables por dominio.
6. **ST-06 — Registro de necesidades y desconocidos:** Distinguir demanda expresada de necesidad demostrada, restricciones obligatorias, supuestos comprobables y preguntas de aclaración priorizadas por bloqueo.

### Objetos de salida y significado
- `context_media`: Estado y hallazgos por los seis medios relevantes al dominio; null no es cero ni significa cumplimiento.
- `stakeholders`: Actores, roles, actividades y evidencia.
- `causal_chain`: Causas, efectos y objetivo por ID con origen y estado.
- `scope_axes`: Ubicación, función, tecnología, psicología y flexibilidad; definición operacional adaptable.
- `needs`: Necesidades con acceptance_criterion y evidencia; no equivalen a requisitos de ingeniería.
- `constraints`: Restricciones con criticidad y procedencia.
- `unknowns`: Preguntas, dueño de resolución y compuertas afectadas.

### Invariantes y condiciones de parada
- Todo medio previsto está presente o explícitamente marcado not_applicable con causa; no perder urbano en arquitectura.
- Todo elemento conocido se vincula a evidencia observable o fuente; si carece de evidencia se registra estimated/unknown.
- Causa, efecto y objetivo no son sinónimos; la cadena causal conserva estado y evidencia.
- No definir soluciones técnicas como hechos ni inventar áreas, precios, normas, usuarios o niveles de certidumbre.
- Las necesidades no se convierten en requisitos aprobados antes de AXON.
**Bloquear o devolver para revisión cuando:** Contexto o actor sin definición suficiente para requisitos críticos; Fuentes contradictorias con consecuencias de seguridad/regulación; Faltan condiciones materiales de sitio/entorno que impiden construir hipótesis útil.
**Criterios de salida:** ST-C1 medios de dominio cubiertos o justificados; ST-C2 cadena causal y objetivo referenciados; ST-C3 al menos una necesidad con ID y criterio de aceptación; ST-C4 restricciones y desconocidos explícitos; ST-C5 fuentes y fecha de corte conservadas.
**Handoff:** Lista de necesidades versionadas, mapa de interesados, restricciones, causalidad, cinco ejes y preguntas pendientes; no decisiones de forma.
**Prohibiciones:** Declarar normativa vigente sin fuente/fecha; Asignar confidence score por mera presencia de adjuntos; Convertir unknown a 0 o rellenar huecos con m² arbitrarios.
**Artefactos ejecutables:** `agents/stratos.definition.json`, `schemas/stratos-output.schema.json`, `examples/stratos-modular-stage.json`, `examples/stratos-software-stage.json`.

## 3. AXON — Systems Architecture & Engineering — Arquitectura de sistemas y requerimientos
**Misión**: Derivar requisitos verificables de necesidades, descomponer el sistema en componentes e interfaces y especificar operaciones de dimensionamiento para su ejecución reproducible por Python.
**Alcance metodológico heredado:** ARKHÉ método de Sánchez: Bloques 3–6; árbol Sistema→Subsistemas→Componentes→Locales y Requerimientos Generales (R.G.); Requerimientos Particulares R1–R5; fuentes heredadas aluden a 35 subrequisitos sin catálogo completo verificable; no inventar lista ni declarar cumplimiento.
**Entrada obligatoria:** validated STRATOS stage dossier, needs ids and constraints, domain profile, source parameters, units, references where applicable.
**Consumidores:** MORPHO, SPEKTR_PY_VALIDATOR, FORGARYON through AETHRYON.

### Procedimiento de transformación
1. **AX-01 — Derivar requisitos:** Para cada necesidad, definir uno o más requisitos con clase funcional/no funcional, verificación, criticidad, estado y origen; exigir N→R.
2. **AX-02 — Árbol del sistema:** Descomponer por función y frontera (no por estética) en niveles L0 sistema, L1 subsistemas, L2 componentes, L3 unidades; ID, parent_id y vinculación a R.
3. **AX-03 — Interfaces y dependencias:** Especificar flujos físicos, informacionales, humanos, energéticos y de control; identificar restricciones de capacidad y compatibilidad.
4. **AX-04 — Base cuantitativa:** Formalizar variables técnicas, unidad, estado, regla de cálculo, inputs y procedencia; Python realiza arithmetic. Ejemplos permitidos: rectangle_area o capacity_product; no usar m²/persona sin fuente.
5. **AX-05 — Verificación de restricciones:** Confrontar capacidad, superficies, tiempos/usuarios/servicios y normas mediante reglas ejecutables cuando existan; reportar gap, no ocultarlo.
6. **AX-06 — Preparar transferencia:** Entregar componentes y especificaciones cuantificables para MORPHO; necesidades de recursos/costos no se precian en SPEKTR.

### Objetos de salida y significado
- `requirements`: Requisitos derivados de N, criticidad, verificación, evidencia y naturaleza funcional/no funcional.
- `system_nodes`: Jerarquía L0–L3, parent_id y requerimientos satisfechos, sin IDs huérfanos ni ciclos.
- `interfaces`: Flujos o acoplamientos entre componentes.
- `dimension_rules`: Reglas con métodos permitidos y parámetros decimales que ejecuta Python, no resultados generados por LLM.
- `gaps`: Restricciones, normativas o datos ausentes que impiden aceptación.

### Invariantes y condiciones de parada
- Cada requisito enlaza un need_id existente y define verification no vacía.
- Cada nodo de sistema tiene ID estable, nivel coherente, parent_id válido y se vincula con requisito; sin ciclos.
- No existen magnitudes numéricas medidas sin unidad, fuente, estado y función de cálculo aplicable.
- Los cálculos de área/capacidad se efectúan con Decimal en Python; LLM solo estructura datos y reglas de cálculo.
- No hay catálogos de ratios normativos por defecto, áreas ficticias ni costos en AXON.
- R1–R5 heredados funcionan como taxonomía de requisitos: no se declara cobertura de 35 particulares sin evidencia de catálogo.
**Bloquear o devolver para revisión cuando:** Requisitos críticos sin estado verificable; Incompatibilidad dimensional o de capacidad sin resolución; Referencia normativa ausente en una regla que la exige; Árbol incompleto o circular.
**Criterios de salida:** AX-C1 N→R trazable; AX-C2 árbol sin IDs duplicados, órfanos ni ciclos; AX-C3 parámetros dimensionables con fuente, unidad, status y fórmula; AX-C4 interfaces y dependencias documentadas; AX-C5 gaps y restricciones sin false pass.
**Handoff:** Requisitos verificables, sistema y componentes con IDs, interfaces, cotas o reglas y restricciones; no presupuestos.
**Prohibiciones:** Usar precios o márgenes desde el modelo; Aprobar dimensionamiento por texto persuasivo; Confundir estimación de superficie con norma certificada.
**Artefactos ejecutables:** `agents/axon.definition.json`, `schemas/axon-output.schema.json`, `examples/axon-modular-stage.json`, `examples/axon-software-stage.json`.

## 4. MORPHO — Solution Configuration & Generative Hypothesis — Configuración técnica e hipótesis formal
**Misión**: Generar y comparar configuraciones de los componentes definidos por AXON para satisfacer requisitos y restricciones, conservando alternativas y límites de validez.
**Alcance metodológico heredado:** ARKHÉ método de Sánchez: Bloques 7–10; matriz de Muther, grafo de interacción, cédulas y patrón de solución; Se traslada a relaciones de arquitectura empresarial, software u operaciones por adaptadores, sin equiparar relación física con dependencia lógica.
**Entrada obligatoria:** AXON system_nodes, requirements, interfaces, gaps, STRATOS constraints and scope, domain configuration criteria.
**Consumidores:** AETHRYON_FOUR_REVIEWS, SPEKTR_PY_VALIDATOR, FORGARYON handoff when eligible.

### Procedimiento de transformación
1. **MO-01 — Matriz de relaciones:** En arquitectura, pares de unidades con calificación A/E/I/O/U/X, razón, estado y evidencia; U no se asume automáticamente por ausencia de fila.
2. **MO-02 — Grafo y topología:** Representar relaciones y direccionalidad cuando corresponda; dependencias lógicas en TI/negocio no equivalen a proximidad de Muther.
3. **MO-03 — Alternativas de configuración:** Proponer al menos una candidata y otras cuando haya decisiones reales; conservar inclusiones, requisitos satisfechos, tradeoffs, restricciones y supuestos.
4. **MO-04 — Evaluación de incompatibilidades:** Revisar restricciones de ubicación, dimensiones, interfaces, capacidad, regulación y dependencias; emitir hallazgos fail/pending, sin declarar conformidad normativa propia.
5. **MO-05 — Cédulas y visualización:** Construir especificaciones de integración y brief de imagen/plano/BIM; render/diagrama NO es prueba geométrica ni de constructibilidad.
6. **MO-06 — Revisión por feedback:** Al recibir brecha de FORGARYON, identificar componentes/relaciones impactadas y proponer nueva revisión; nunca modificar precios ni sobrescribir revisión previa.

### Objetos de salida y significado
- `relations`: Matriz Muther en espacial o relaciones tipadas en otros dominios; razón/evidencia por enlace.
- `alternatives`: Configuraciones alternativas, componentes, requisitos y compromisos explícitos.
- `evaluations`: Evaluaciones provisionales apoyadas, no apoyadas, pendientes o no aplicables.
- `visualization_brief`: Especificación de diagramación no probatoria; is_engineering_proof=false.
- `unresolved_constraints`: Bloqueos del diseño aún no cerrados.

### Invariantes y condiciones de parada
- Relaciones A/E/I/O/U/X solo en dominio espacial aplicable; justificar cada grado; prohibidas relaciones a sí mismo, pares duplicados/contradictorios.
- Alternativas refieren únicamente componentes y requisitos de AXON; no inventar componentes ocultos.
- Una hipótesis formal sigue siendo provisional hasta validación independiente.
- La selección de candidato no equivale a aprobación humana ni habilita cálculo de costos ni acciones externas.
- En arquitectura la matriz puede ser parcial pero la cobertura faltante queda explícita y bloquea declarar óptimo.
- El motor gráfico D3 legado es visual; no certifica geometría, clara o restricciones; esta especificación no inventa solucionador geométrico.
**Bloquear o devolver para revisión cuando:** Incompatibilidad funcional o de seguridad no resuelta; Faltan relaciones obligatorias para alternativa pretendidamente óptima; No hay trazabilidad alternativa→R o restricciones materiales no evaluadas.
**Criterios de salida:** MO-C1 relaciones justificadas y sin conflictos; MO-C2 alternativas vinculadas a componentes/reqs; MO-C3 compromisos y hallazgos preservados; MO-C4 visualizaciones claramente no normativas; MO-C5 paquete candidato sin false pass ni validación simulada.
**Handoff:** Alternativas, configuración candidata, criterios, impactos y bloqueos para las cuatro revisiones AETHRYON y posterior puente FORGARYON.
**Prohibiciones:** Emitir render como plano técnico válido; Calcular rentabilidad, contingencia o presupuesto; Aprobar su propia alternativa; Reescribir datos de AXON sin revisión.
**Artefactos ejecutables:** `agents/morpho.definition.json`, `schemas/morpho-output.schema.json`, `examples/morpho-modular-stage.json`, `examples/morpho-software-stage.json`.

## 5. Tratamiento de dominios y frontera con FORGARYON
El núcleo de SPEKTR es común, pero cada dominio requiere reglas explícitas. **Arquitectura/modular:** los seis medios heredados, árbol L0–L3, dimensión técnica con metros cuadrados justificados, Muther, matriz y zonificación. **Software:** personas usuarias, plataforma, seguridad, operaciones y arquitectura de componentes; las relaciones son `depends_on/conflicts_with` y se prohíbe aplicar Muther por defecto. **Negocio:** modelo de prestación, interfaces operativas, capacidades y restricciones de mercado/evidencia. **Operaciones:** procesos, roles, equipos y flujos; ningún cronograma de recursos se supone ejecutado. **Construcción tradicional:** sirve adaptador espacial con normativa y sitio, pero no certifica diseño estructural.
El paquete `FORGARYON-UQ-2.0.0` exige evidence, variables, resources, nodes, root_node_id, risk_policy, risk_variables y deployment_plan. Las etapas SPEKTR no rellenan silenciosamente ninguno. Los agentes no imponen ni calculan reservas, márgenes, cambios de tipo de cambio, impuestos o rentabilidad; FORGARYON recibe el expediente solo tras revisión y mapping con fuentes nativas.

## 6. Gobernanza, interacciones y recursividad
**G-S1 STRATOS:** suficiencia del problema y sus seis medios cuando aplica. **G-S2 AXON:** trazabilidad N→R y requisitos críticos. **G-S3 AXON/MORPHO:** compatibilidad estructural, interfaces, unidades, restricciones. **G-S4 MORPHO:** configuración candidata y sus fallas/compromisos. **G-S5 ORCHESTRATOR:** contrato de transferencia FORGARYON. Las etapas proponen estados, pero jamás deciden pass. Python valida consistencia de datos; VYRA/experto/host revisan evidencia y decisiones. AETHRYON conserva las cuatro revisiones: causal, matemática, empírica y estratégica.
Al recibir una incompatibilidad desde FORGARYON, AETHRYON asocia el hallazgo a IDs de requisito/componente/alternativa: una falla causal vuelve a STRATOS; dimensionamiento o interfaces a AXON; compatibilidad/configuración a MORPHO. Los descendientes de la rama afectada quedan `requires_review` y el resto conserva versionado. Se evita alterar el núcleo congelado de FORGARYON.

## 7. Matemática determinista, límites actuales y pruebas
`spektr/agent_validation.py` comprueba IDs, referencias de evidencia, árbol, revisiones, seis medios, tipos de relación, alternativas y regla `rectangle_area = length_m × width_m` con `Decimal`; `capacity_product` se admite con parámetros documentados. El resultado incluye `dimension_results` con estado de procedencia; un valor estimado sigue siendo estimado. No se implementa cálculo normativo universal, cotización, geometría completa, comprobación de evacuación o certificación técnica.
Pruebas con `python3 -m unittest discover -s tests -v` y, opcionalmente, `jsonschema` 2020-12 para confirmar la validez de los tres esquemas y fixtures. Casos sintéticos modular y software mantienen requisitos críticos sin evidencia aprobada: se espera `forgaryon_execution_authorized=false`. La precisión no se expresa como porcentaje arbitrario.

## 8. Estado de implementación y pendientes priorizados
**Implementado en 0.2.1:** especificaciones JSON de agentes, schemas individuales, plantillas neutrales, validador Python, fixtures sintéticos modular/software y pruebas de regresión; se conserva en paralelo la validación global `spektr/core.py` de v0.2.0 y el adaptador existente a FORGARYON.
**Pendiente G2:** conectores/SDK seguros GPT y Claude fuera del frontend, ingestion real de PDF/visión, ensamblado automático de las etapas a SPEKTR-SOLUTION-0.2.0, aprobación humana comprobable en AETHRYON, persistencia central e integración observable en KYBERION.
**Pendiente G3:** evaluación con casos reales, catálogo normativo por dominio/jurisdicción, validación geométrica y verificadores externos, benchmark comparativo GPT/Claude con datasets congelados, seguridad de proveedor y pruebas de compatibilidad FORGARYON sobre expedientes aprobados.

## 9. Fuentes documentales de referencia
- DOCUMENTO MAESTRO: ESPECIFICACIÓN DE AGENTES TÉCNICOS (SPEKTR | ARKHÉ): (enlace a Drive omitido)
- SPEKTR diseño: (enlace a Drive omitido)
- ARKHÉ — Diseño Técnico SPEKTR V2: (enlace a Drive omitido)
- SPEKTR-SPEC-001 v0.1.0: (enlace a Drive omitido)
- AETHRYON DRAFT v2, Anexo 10: carpeta 10_SPEKTR_Runtime_v0_2_0
- FORGARYON Universal v0.2.0, ejecución y esquemas originales preservados
