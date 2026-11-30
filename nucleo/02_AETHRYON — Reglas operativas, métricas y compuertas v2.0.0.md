---
tipo: anexo
estado: sin-clasificar
version: 2.0.0
fecha_corte: 
fecha_importacion: 2026-11-11
fuente_url: 
procedencia: iCloud
origen_docx: "02_AETHRYON — Reglas operativas, métricas y compuertas v2.0.0.docx"
sha256_docx: 401fa6257589cff6d3ccdc50415c988e2c2658a48b83595ea6a353b565fed9e1
conversion: automatica (docx_a_md.py); revisar tablas y fórmulas contra el .docx
relacionado: []
tags: [conversion/docx]
---

> **Conversión automática** de `02_AETHRYON — Reglas operativas, métricas y compuertas v2.0.0.docx`. El `.docx` es el original y no se modificó. Imágenes extraídas: 0. Formas o iconos omitidos: 0.

AETHRYON OS · RAUVIA

# Reglas operativas, métricas y compuertas

DRAFT v2.0.0 · 18 de octubre de 2026

# 1. Política de continuidad matemática

Se conserva la familia de fórmulas del prompt maestro v3 y del playbook AETHRYON v2. No se recalibran pesos con los dos casos localizados ni con valoración subjetiva. Nuevos pesos requieren versión, conjunto de calibración, evaluación separada y aprobación metodológica.

El SAS es un índice de priorización estratégica, no probabilidad de éxito. Su signo no distingue oportunidad y amenaza porque incorpora el valor absoluto del momentum: la dirección y el efecto sobre cada actor deben informarse aparte.

No se agrega una puntuación de «calidad del modelo» al SAS: la calidad de ejecución se evalúa por separado para evitar doble conteo.

# 2. Diccionario del núcleo

SQS: 0–10. Fuente primaria o altamente confiable 0–2; dato cuantitativo claro 0–2; vigencia 0–1; evidencia contractual/regulatoria/institucional 0–2; convergencia 0–2; transmisión clara 0–1. Se guarda la razón de cada componente.

ORYON: 1 narrativa, AVI 2; 2 exploración, AVI 4; 3 construcción de capacidad, AVI 5; 4 presupuesto, AVI 5; 5 ejecución física, AVI 3. Sus horizontes heredados son orientativos y deben contextualizarse por sector, no promesas temporales.

NOX = (disponibilidad + frecuencia + auditabilidad + transparencia contractual + riesgo narrativo) / 10. Cada factor 0–2; valores altos indican mayor opacidad.

Poder actual: escala ordinal 1–5, con evidencia por actor y fuerza.

M_bruto = D × (I + P + C + R), donde D ∈ {-1,0,1}; I, P, C ∈ [0,2] y R ∈ [1,3]. Para el perfil heredado se usan puntuaciones enteras.

Momentum Real: +7…+9 → +2; +3…+6 → +1; −2…+2 → 0; −6…−3 → −1; −9…−7 → −2.

Momentum Confiable = Momentum Real × (1 − NOX × 0.5).

T: 0.5 débil; 1 plausible; 1.5 clara; 2 fuerte y accionable.

SAS = (SQS / 10) × AVI × (1 + |Momentum Confiable| / 2) × T. Dominio teórico del perfil: 0–20.

Bandas v2 sin huecos: [0,3] observar; (3,6] monitorear; (6,9] investigar; (9,13] priorizar; (13,20] prioridad crítica. Corrigen los huecos entre 3 y 3.1 y el solapamiento de 13 en la tabla heredada.

Los cálculos conservan precisión completa. Se muestran dos decimales; la banda se determina antes de redondear.

# 3. Valores desconocidos

Cada variable tiene value y status: observed, estimated, unknown, not_applicable o disputed.

Unknown y not_applicable usan value=null. Estimated requiere método y supuestos. Disputed conserva valores alternativos y sus fuentes; no se promedia para ocultar contradicción.

Momentum=0 exige evidencia compatible con estabilidad o el rango neutro calculado. Falta de información produce null, nunca cero.

Si un insumo obligatorio del SAS falta, SAS=null y se explica cuál. Solo puede presentarse un rango exploratorio cuando sus límites estén justificados; debe etiquetarse como escenario y no como cálculo confirmado.

No asignar arbitrariamente confidence_score=0.92. La confianza cualitativa debe tener fundamentos; un porcentaje exige un procedimiento calibrado y un objeto definido.

# 4. Prioridad y suficiencia de decisión

Se reportan dos ejes: prioridad de atención y suficiencia para la decisión solicitada.

La prioridad puede ser alta aunque la evidencia aún no permita comprometer recursos.

Suficiencia: exploratoria, sustentada con condiciones, o no sustentada. Se fundamenta con evidencia, dependencias, contradicciones, capacidades y alcance; no es una nueva probabilidad.

Ejemplo sintético: SQS=10, AVI=5, Momentum Real=2, NOX=1, T=2 produce Momentum Confiable=1 y SAS=15. La alta prioridad no resuelve la opacidad.

Regla de resolución: con NOX>0.80, la salida identifica los hechos críticos no observables, propone adquisición de evidencia o escenarios y registra «opacidad crítica». No transforma por sí sola SAS>13 en ejecución inmediata.

Una medida reversible y autorizada puede ser razonable bajo incertidumbre si se explican su costo, alcance y condición de revisión. Se conserva la diferencia entre actuar preventivamente y afirmar que una hipótesis está confirmada.

# 5. Controles automáticos

Control de procedencia: toda afirmación material tiene evidencia, supuesto explícito o etiqueta de hipótesis.

Control causal: se registra mecanismo, alternativa y condición de refutación.

Control matemático: dominio, unidades, componentes, fórmula y versión. JSON válido no implica datos verdaderos.

Control empírico: vigencia, independencia, contraevidencia y alcance.

Control estratégico: conexión entre hallazgo y decisión; capacidad de implementar; condiciones de abandono.

Control de autorización: la recomendación no equivale a permiso de ejecución externa.

Estados de compuerta: pass, fail, pending, not_applicable. Cada uno tiene razón y componente afectado.

# 6. Dependencia y doble conteo

Cada evidencia incluye grupo de procedencia y grupo causal. Cinco artículos que repiten el mismo anuncio no son cinco confirmaciones independientes.

Convergencia en SQS y en momentum se conserva por compatibilidad, pero se declara la reutilización. La calibración deberá evaluar si genera redundancia.

Una noticia posterior compatible con una hipótesis se registra como apoyo; no demuestra automáticamente todas las causas o recomendaciones del caso.

# 7. Interfaces especializadas

TESSARYON conserva fórmula, compuertas y estados del playbook v1. «No demostrado» no equivale a «demostrado que no existe». Una puntuación baja por falta de datos no prueba ausencia de actividad.

ELYTHERION conserva sus modelos originales. CRI, CVI y ECI no se tratan como sinónimos: se guarda identificador, definición, fórmula y documento de origen. Donde falten componentes o escalas no se calcula; se entrega el mapa cualitativo y el faltante. POC no se presenta como probabilidad antes de calibración.

NEXARYON conserva sus compuertas de problema, compra, operación y repetición. Un promedio alto no compensa una compuerta fallida.

KERYTHION mantiene restricciones, separación score/probabilidad y autorización humana de asignación de capital.

SPEKTR CONTEXT debe registrar los seis medios: humano, económico, físico/climático, tecnológico, político/regulatorio y urbano. El JSON heredado omite dos; la interfaz v2 exige los seis y permite null fundamentado.

SPEKTR SYSTEMS registra origen y vigencia de cada parámetro de dimensionamiento. No infiere una norma a partir de un valor típico.

# 8. Ejemplos de aceptación

NOX=0 conserva momentum; NOX=1 conserva la mitad de su magnitud.

SQS=0 da SAS=0 si los demás insumos existen.

SQS=10, AVI=5, Momentum=2, NOX=0, T=2 da SAS=20.

Momentum negativo y positivo de igual magnitud dan el mismo SAS, pero distinta lectura por actor.

Un insumo desconocido impide un SAS puntual.

SAS=3.05 pertenece a monitoreo; SAS=13 pertenece a priorizar.

Estos ejemplos comprueban consistencia de reglas. No prueban capacidad predictiva.
