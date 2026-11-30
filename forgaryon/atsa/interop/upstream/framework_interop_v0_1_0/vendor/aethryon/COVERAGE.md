# Cobertura y trazabilidad matemática

Los números corresponden a `references/`. Las URL, títulos y fechas de modificación están en SOURCE_MANIFEST.json. Núcleo integrado 01–06 leído; los playbooks se utilizan como referencia y el núcleo v2 prevalece en los conflictos resueltos. No se cargaron todas las extensiones del ecosistema: se seleccionaron las fuentes matemáticas de este núcleo.

| Motor / fuente | Operaciones implementadas | Límite deliberado |
|---|---|---|
| AETHRYON v2, refs 02 y 07–09 | SQS; NOX; momentum bruto, real y visual; AVI por nivel ORYON; momentum confiable; SAS y bandas | Los componentes se califican fuera del código con rúbrica y evidencia. Poder ordinal no se infiere. Prioridad no determina suficiencia ni permiso. |
| TESSARYON v1, ref 11 | B, G, PT con máximo por evidencia indispensable; certeza; condiciones estrictas; cadena T1–T8, ICC, E1–E9 y salto aparente | D/Q/I/R/S/O y conteos llegan validados. No se inventa una fórmula ausente para S o agregación de fuentes. No incluye cadenas con transiciones no aplicables; resolverlas antes o mantener pending. |
| NEXARYON v1, ref 12 | EH, PS, PC, IPP; ocho compuertas explícitas no compensatorias | G de PC debe aportarse en [0,1]; no existe equivalencia automática entre EH alto y contrato. No se automatiza juicio de viabilidad. |
| ELYTHERION, refs 10, 15, 16 | Readiness, CR geométrico, CAI/JSD normalizada, DBF, ECI; derivada instantánea del stock; ETR min-max por rutas | Escalas CRI/CVI no armonizadas: no disponibles. POC=null. Dependencias, persistencia, eficiencia, lambda, centralidad y sustitución deben especificarse. No se estima una trayectoria ODE ni una fecha futura desde una derivada puntual. |
| KERYTHION v1.1, ref 13 | CFS con cobertura y renormalización; CTRL, CCI, VCE, TCI, PFS; KQS geométrico; cash flow, valoración descontada, ES discreto ponderado, EVSI por estados y señales, EL/retorno de deuda, LSR, MCV, Brier y LogLoss | Componentes normalizados entran declarados. No implementa estimación de percentiles/cohortes, Bayes factors, HSMM, hazard/survival, Black–Litterman, Monte Carlo u optimización de cartera. Requieren modelos, datos, distribuciones y política adicionales. |
| K8 experimental, ref 14 | Comisión e IVA, D/S/G/L/RR, fricción, break-even; tamaño entero por caja/riesgo/concentración/liquidez; régimen y ruptura confirmada | Stop y target se aportan como precios ejecutables ya ajustados; no vuelve a descontar spread. ADV20 es importe monetario por sesión. Presupuesto de riesgo, reserva y límites explícitos. No es un backtest, monitor de mercado ni ejecutor. No incluye pullback sin definición técnica cerrada. |
| NEXARYON-CI ISC y FIC, refs 17–18 | ISC y penalizaciones; FIC general, CE y seis dimensiones separados; curiosidad, relevancia, utilidad, atención, empírico y clickbait; mezcla pre/post, gaussian, tasa suavizada, VIC, efectos ISC y TYCHE | Son índices, nunca probabilidades calibradas. ER puede superar 1 por interacciones múltiples: se devuelve tasa bruta y no se introduce silenciosamente a un índice [0,1]. SR normalizada, VR95 e historial quedan bajo responsabilidad del preparador. |
| NEXARYON-CI, ref 19 | Registro de fórmulas base TAS, PRI, EDS, CFI, OTS, CIV, ETI, CLS, NFS, CTAAS, CRS, OCS, OS, CI; CIV ajustado; DCRI, CA, CQ, OR y descuento por CI; TLOI base | Los nombres `*_BASE` NO incluyen penalizaciones ni máximos de sus compuertas. DCRI requiere valores operativos ya ajustados. Sus compuertas numéricas son necesarias, no certificación. IAS: la fórmula no apareció en texto ni en lectura nativa; se acepta como entrada validada, no se inventa. Tablas/ecuaciones embebidas no recuperables quedan como lectura parcial. |
| TYCHE, ref 19 | Dimensiones ponderadas AR/TS/CR/CA/SV/PC y confianza con namespace propio; frecuencia/saturación; TEI geométrico, cap 64 por gates, NPE y CARS | `TYCHE_CONFIDENCE` no equivale a TCI de KERYTHION. No se infiere exposición observada desde diseño potencial. CARS no es probabilidad. |
| ANANKE / HEPHAESTUS, refs 20–21 | Índices ponderados; convergencia ejecutable; atenuación de impacto y ajuste por estabilización | Las dimensiones de impacto/retrabajo deben llegar orientadas con rúbrica favorable. Aprendizaje y penalización de eventos no implementados por falta de límites de saturación/política. |

## Registro utilizable

`aethryon.runtime.OPS` enumera las operaciones disponibles. `aethryon.mathcore.WEIGHTS` enumera las dimensiones, pesos y dominios de `index`. Una operación no implementada genera error, no una cifra sustituta. Una entrada nula conserva unknown; un dominio inválido genera BLOCKED_CALCULATION en ejecución por lote.

Los estados de progreso industrial, profundidad ORYON y madurez documental no se mezclan. Una cifra `calculated` significa que la operación fue calculada; puede acompañar un gate fail, una señal desconocida o una ausencia de permiso.

## Convenciones de implementación

1. CAI usa JSD con logaritmo natural dividido por ln(2), equivalente a JSD en bits: distribución igual → 1; soportes disjuntos → 0. Hace explícita la normalización de ref 15.
2. ECI exige factores [0,1], pesos no negativos con suma exactamente 1. Es un perfil de implementación declarado; factores fuera de escala requieren otra especificación, no clipping silencioso.
3. Tasas y unidades se fijan antes del cálculo. El código no convierte MXN/USD ni meses/años y no verifica congruencia económica entre unidades aportadas.
4. Valuation aplica exactamente FCF_t/(1+WACC_t)^t, como el documento; no sustituye esa fórmula por encadenamiento de tasas forward.
5. ES utiliza la masa exacta de la cola discreta, incluida una fracción del escenario en el límite. No confundir confianza de cola con probabilidad de éxito.
6. EVSI exige una matriz de verosimilitud por señal y estado; no deriva probabilidades de índices cualitativos.
7. Los ejemplos K8 son aritmética sintética. Comisión/IVA son parámetros de ese ejemplo documental; no se afirma que sean tarifas actuales del usuario.
