# AF-ADR-002 · Riesgo analítico separado de dinero

Estado: adoptado para DRAFT 0.1.0.

Contexto: NOX mide opacidad y SAS prioridad; convertirlos a porcentajes de contingencia introduciría una fórmula sin calibración y podría distorsionar margen y precio.

Decisión: preservar reserva nativa o transferir suma de importes MXN documentados. Solo se modifica `commercial.risk_fixed`; el previo debe ser cero en ese modo. Rechazar duplicación de grupo causal y registrar field_bindings. Mantener política CE 40% sobre costo completo y tratamiento nativo de comisión/IVA.

Consecuencias: no existe tabla NOX→pesos ni SAS→recargo. La asignación del importe requiere escenario o evidencia explicados. El analista debe comprobar duplicación semántica con recetas. La política del puente rechaza excepciones comerciales; no altera el mecanismo de excepción del framework fuera de esta ruta.

Aceptación: variar NOX u ORYON conserva total; reserva explícita reproduce un cálculo nativo con el mismo risk_fixed; doble reserva se rechaza y la entrada original no se muta.
