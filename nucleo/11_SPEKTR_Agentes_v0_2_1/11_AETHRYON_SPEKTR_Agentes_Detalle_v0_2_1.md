# AETHRYON DRAFT v2 — Anexo 11: Orquestación detallada STRATOS / AXON / MORPHO

**Versión:** 0.2.1 · **Fecha:** 31/10/2026 · **Estado:** DRAFT experimental · **Complementa:** Anexo 10 v0.2.0, SPEKTR-SPEC-001 v0.1.0 y documentos 01–06, sin reemplazarlos.

## Mandato

SPEKTR no es otro Command Center ni otro motor financiero. Es la capacidad de ingeniería de necesidades y configuración técnica. AETHRYON ORCHESTRATOR decide activarlo cuando se debe construir o cambiar una capacidad; **KYBERION** observa y administra; **FORGARYON Universal 0.2.0** cuantifica recursos, costos y plan operativo una vez exista expediente apto y encargo válido.

## Etapas independientes de análisis

**S1 — STRATOS (Context & Requirements Intelligence).** Recibe `SPEKTR-CASE-0.2.0` y evidencias identificadas. Aplica M1–M6 por adaptador de dominio, sociograma causa-efecto-objetivo y cinco ejes de alcance: ubicación/entorno, función, tecnología, psicología/impacto y flexibilidad. Produce JSON con actores, necesidades, restricciones y preguntas críticas. `G-S1` se revisa fuera del modelo; ausencia de evidencia no se reemplaza por hipótesis aprobadas.

**S2 — AXON (Systems Architecture & Engineering).** Recibe salida STRATOS. Deriva requisitos verificables N→R, jerarquía L0–L3, interfaces, cantidad de capacidad y reglas de dimensionamiento con unidades y fuente. Python `Decimal` calcula áreas/cantidades cuando hay parámetros; no hay precios SPEKTR. AETHRYON evalúa `G-S2` y `G-S3`. La mención heredada a «35 requerimientos R1–R5» no constituye un catálogo normativo operativo hasta aportar fuente íntegra y versión.

**S3 — MORPHO (Solution Configuration).** Recibe STRATOS y AXON. En proyectos espaciales propone relaciones A/E/I/O/U/X, alternativas y patrones de solución; en software/negocio/operaciones usa relaciones tipadas de arquitectura y dependencia, sin inventar adyacencias. Produce evaluaciones preliminares, límites y brief de visualización no probatorio. AETHRYON evalúa `G-S3` y `G-S4`. Render o diagrama no prueba cumplimiento.

## Secuencia y compuertas

ORCHESTRATOR prepara expediente → S1 STRATOS → validación semántica/sources → S2 AXON → cálculo Python y revisión de requisitos → S3 MORPHO → validación semántica/sources → cuatro revisiones AETHRYON causal/matemática/empírica/estratégica → G-S1..G-S5 verificadas por host humano → ensamblado `SPEKTR-SOLUTION-0.2.0` → `AF-SPEKTR-HANDOFF-0.2.0` → FORGARYON → decisión/OBSIDIUM. **La rutina de ensamblado y la aprobación autenticada siguen pendientes de implementación; no se declara la ruta ejecutada end-to-end.**

Los agentes solo declaran `proposed`, `blocked` o `requires_review`. Las compuertas nunca se autoaprueban por el modelo. Si hay contradicción de evidencia, se llama a VYRA o se bloquea. Si FORGARYON detecta déficit de recursos, AETHRYON enruta un nuevo versionado a la etapa con IDs afectados, conservando todos los análisis previos; SAS/ORYON/NOX no alteran precios.

## Contratos y adaptadores

`SPEKTR-STAGE-0.2.1` es neutral para OpenAI/Anthropic. La carpeta FORGARYON `SPEKTR_Agents_v0_2_1` contiene definiciones de STRATOS, AXON, MORPHO; 3 JSON Schemas; política y prompts; validador Python; ejemplos modular/software y pruebas. Los esquemas de salida por etapa son un contrato **nuevo** que complementa el global SPEKTR-SOLUTION-0.2.0; no se confunden los namespaces ni se cambian fórmulas de FORGARYON.

## Reglas de activación y observabilidad

- `CREATED/LOADING`: validar actor, dominio, evidencia, permisos, fecha de corte, fuentes.
- `PLANNED`: asignar secuencia, adaptador de dominio y prioridades de verificación; documentar modelo/proveedor.
- `ANALYZING`: registrar ejecución por agente, input hash y output hash; no usar etiquetas READY ficticias.
- `REVIEWING`: validador Python, VYRA, revisiones expertas, compuertas.
- `READY`: únicamente si el host verificó todas las condiciones y el expediente de transferencia está completo.
- `DELIVERED`: comunicar contenido y limitaciones; no implica compra, publicación ni ejecución externa.

Estados que KYBERION puede mostrar por etapa: `queued`, `running`, `requires_review`, `blocked`, `validated_structurally`, `approved_by_host` (último solo con constancia auténtica). Una interfaz no puede crear o firmar esos estados por inferencia LLM.

## Aceptación del anexo

**Operativo parcialmente:** existen definiciones individuales, schemas, políticas, ejemplos y validación Python sin proveedores conectados. **Pendiente:** aprobación real, motor completo de diseño geométrico, intake multimodal, ensamblador hacia solution maestro, pruebas con casos reales y ejecución en AETHRYON. `unknown != 0`, las hipótesis siguen estimadas y FORGARYON conserva propiedad de costos y planificación.

**Referencias:** SPEKTR diseño; Documento Maestro SPEKTR | ARKHÉ; ARKHÉ Diseño Técnico SPEKTR V2; SPEKTR-SPEC-001 v0.1.0; AETHRYON Anexo 10 v0.2.0; FORGARYON Universal 0.2.0. La versión heredada de dos agentes es documentación histórica, reconciliada conceptualmente con la tríada pero no migración funcional verificada.
