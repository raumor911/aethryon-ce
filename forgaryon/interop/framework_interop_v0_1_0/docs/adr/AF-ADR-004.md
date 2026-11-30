# AF-ADR-004 · Núcleos intactos y reproducción aislada

Estado: adoptado para DRAFT 0.1.0.

Contexto: AETHRYON usa Decimal 50/HALF_EVEN; FORGARYON depende del contexto estándar de 28 dígitos y redondeos monetarios HALF_UP. Importaciones globales o contexto alterado podrían afectar resultados.

Decisión: incluir distribuciones originales congeladas y ejecutar cada motor en subprocess Python con -I, ruta fija y contexto explícito. Canonizar datos y rechazar floats, constantes no finitas y claves duplicadas. Verificar LOCK antes del cálculo. No insertar hora actual.

Consecuencias: se conserva reproducción y se reduce acoplamiento de importaciones. Crear procesos añade costo local, todavía no medido para producción. Un timeout se devuelve como error operativo; no es una salida de negocio determinista. El aislamiento no es sandbox ni autentica al editor. Versiones distintas de Python requieren regresión.

Aceptación: mismo JSON da mismos bytes en repeticiones y semillas de hash; contexto Decimal del llamador no cambia resultados; regresión de ambos núcleos y verificación de manifiestos originales.
