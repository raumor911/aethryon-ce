# ADR-002 · Plan operativo determinista sin alterar las finanzas

Estado: implementado, DRAFT 0.2.0. Fecha: 29 de octubre de 2026.

## Contexto

Cuantificar recursos no define el orden de ejecución. FORGARYON necesita generar secuencias verificables para obra civil, prefabricación/logística/montaje, lanzamiento de negocio y Build/Deploy/Verify. Una secuencia redactada por un LLM puede omitir dependencias o producir acciones fuera de dominio.

## Decisiones

**Un único origen del plan.** `deployment_plan` es la entrada canónica, tipada por dominio. `deployment_execution_plan` es el resultado derivado. No se mantienen dos planes editables con nombres distintos. El contrato exige fases, tareas, duración, acción, parámetros, dependencias, artefactos y tratamiento de costo explícito.

**Vocabulario cerrado y versionado.** `deployment_profiles.py` define cuatro perfiles y 16 acciones. Cada acción tiene parámetros cerrados, roles de fase permitidos, tipos de artefactos de entrada/salida y capacidad requerida del host. Una acción modular exige un recurso físico de tipo módulo prefabricado y una cantidad con unidad compatible. Una futura industria o acción se incorpora mediante nueva política, esquema y pruebas; no mediante un comando arbitrario.

**DAG operacional separado.** El planificador añade las barreras secuenciales del perfil entre las fases declaradas y conserva las dependencias explícitas. Ordena topológicamente con desempates estables, rechaza ciclos y referencias inexistentes, y genera orden, lotes de tareas disponibles y horas relativas de inicio/fin. Las tareas de una fase pueden tener dependencias internas. Toda fase declarada debe contener tareas.

**Artefactos con causalidad.** Un output tiene un único productor. Cada input debe existir, tener el tipo requerido y provenir de una tarea antecesora o de un artefacto externo con evidencia. No basta con que un ID aparezca en el documento para considerarlo disponible. La planificación no afirma que el artefacto físico o digital ya se haya producido.

**Costo conservado por propiedad única.** Cada hoja financiera se asigna exactamente a una tarea. El planificador consume el libro de cargos calculado, sin recalcular precios ni inferir cantidades desde las duraciones. Reconcilia los presupuestos de todas las tareas contra CapEx, OpEx, contingencia y total de los tres escenarios. Una tarea sin partida exige `no_incremental_cost` y justificación; no se crea un cero implícito por omisión.

**Planificación y ejecución externa separadas.** La salida contiene descriptores de acciones para un futuro adaptador del host. No ejecuta shell, APIs, Vercel, compras ni logística. `actions_executed=false` y `external_actions_enabled=false` son obligatorios. El parámetro `provider=vercel` expresa el destino del adaptador y no constituye una integración de red.

## Consecuencias

El núcleo de cálculo permanece intacto y el plan operativo puede verificarse por separado. La entrada compuesta, la proyección financiera, el resultado financiero y el plan derivado conservan hashes vinculados. Cambiar tareas no cambia el costo si la proyección financiera permanece igual; cambiar los recursos invalida la vinculación con un cálculo previo.

Las duraciones son datos explícitos en horas relativas. El cálculo de precedencias no realiza nivelación de cuadrillas, calendario laboral, dimensionamiento técnico ni estimación automática de duración. Una operación recurrente se representa como un marcador de activación de duración cero; sus cargos económicos conservan el horizonte completo. Las horas relativas no son fechas comprometidas de obra o puesta en producción.

El estado de una tarea permanece `NOT_EXECUTED`. Los criterios de aceptación se referencian, pero no se simulan verificaciones de HTTP, permisos, ingeniería o mercado. La autenticación del responsable y el registro de ejecución real corresponden al host y a sus adaptadores, fuera de este encargo de lógica pura.
