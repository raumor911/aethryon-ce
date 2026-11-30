# AF-ADR-006 · Expediente inmutable y handoff M10

Estado: adoptado para DRAFT 0.1.0.

Contexto: el resultado interno contiene costos y utilidad; Report Studio ya define salidas comerciales, pero su renderer no está integrado al núcleo 2.3.1. La plantilla de plan heredada sigue identificada como 2.2.

Decisión: generar un plan nuevo que incluye M02C y declara M09/M10 omitidos con motivo; preservar plantilla y modules.json originales para su alcance histórico. Crear revisiones con hash anterior, mantener salida exclusiva en CLI y devolver a M10 solo una referencia interna, candidatura y elegibilidad. El puente no anuncia documentos generados.

Consecuencias: los dos paquetes comparten contrato y lock; cada lado agrega una guía de entrada. La aplicación debe guardar solicitudes/resultados y verificar antecedentes; no existe base de datos incorporada. M10 debe proyectar campos comerciales y verificar formato para no revelar costos. Una futura integración del renderer exige contrato, conciliación y pruebas propias.

Aceptación: se rechaza sobrescribir salida; resultado incluye hashes; handoff declara renderer_executed=false; E3 nunca se presenta como final enviado.
