# AF-ADR-001 · Contrato explícito entre dos frameworks

Estado: adoptado para DRAFT 0.1.0. Fecha: 29-oct-2026.

Contexto: un resumen narrativo de riesgo no es una entrada presupuestal verificable. Ambos frameworks ya tienen contratos y versiones diferentes.

Decisión: usar un sobre `interop-request` que conserva los payloads nativos y produce `execution-plan` y `interop-result`. Separar versión del puente, esquema, política y núcleos. Validar referencias y fechas, no solo sintaxis JSON. Mantener ORYON y E0–E5 con namespaces distintos.

Consecuencias: el agente prepara datos; Python genera el plan y calcula. No se convierten todas las metodologías a un único score. Los campos nuevos del sobre requieren contrato versionado. Los esquemas nativos internos conservan validaciones de sus motores y no se presentan como completos por anidarse aquí.

Aceptación: rechazo de versión incompatible, identidad cruzada incorrecta, campos externos desconocidos y referencias faltantes; conservación de la salida nativa.
