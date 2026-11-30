# ADR-001 · Recursos universales, tiempo y cálculo exacto

Estado: implementado, DRAFT 0.2.0. Fecha: 29 de octubre de 2026.

## Contexto

FORGARYON OS v2 debe admitir construcción, ingeniería modular, negocios y TI sin introducir fórmulas distintas por industria ni perder la trazabilidad. Un material, una hora de desarrollo y una licencia comparten una relación cuantitativa, aunque su naturaleza y calendario sean diferentes.

## Decisiones

**Ontología por ejes.** El contrato distingue `kind` —consumable, human_time, fixed_asset— de `modality` —physical, human, digital— y `subtype`. Uniones cerradas en JSON Schema prohíben combinaciones incompatibles. Python utiliza `PhysicalResource`, `HumanTimeResource` y `DigitalResource`. Ninguna clase cambia la fórmula de costo por llamarse material, módulo o token.

**Clasificación y calendario separados.** Cada uso declara CapEx/OpEx y un cargo único o recurrente. No se infiere la clasificación presupuestal desde el tipo de activo. El horizonte comienza el primer día de un mes; la recurrencia factura por adelantado cada 1 o 12 meses dentro de un intervalo semiabierto. Una anualidad del mes 0 genera un cargo dentro de 12 meses y dos dentro de 13. No hay prorrateo diario ni depreciación implícita.

**Ensamblajes como DAG.** Los hijos se referencian por ID y multiplicador adimensional. El cálculo en postorden iterativo resuelve hojas antes que padres, rechaza ciclos y permite reutilizar definiciones. Una referencia significa una ocurrencia con costo; un activo compartido debe aparecer una sola vez en su ancestro común. Las estructuras son finitas y tienen límites publicados, sin depender de la recursión de funciones Python.

**Aritmética preservada.** El núcleo universal financiero 0.1.0 y su esquema se incluyen sin cambios en `_quantification_v1/`. Una proyección explícita, versionada y con hash elimina únicamente los ejes descriptivos nuevos y el plan operativo. La regresión compara el resultado financiero completo con la ejecución directa de esa proyección. El motor físico/comercial histórico 2.3 no se sustituye ni se renumera silenciosamente.

Los valores decimales ingresan como strings. Las operaciones internas usan fracciones exactas; se rechazan floats. La fórmula base es `cantidad × precio / cantidad_base_del_precio`. HALF_EVEN se aplica por separado a base y contingencia de cada cargo agregado. Los totales monetarios suman exactamente el libro redondeado; la auditoría conserva los cocientes exactos.

**Riesgo paramétrico explícito.** La contingencia es `base × min(tope, suma de tasas por dimensión/nivel)`. Las tasas provienen de una política con versión, estado, evidencia y justificación. Se aplican una vez en las hojas. Un nivel desconocido o sin mapa bloquea; dos riesgos de la misma dimensión no pueden acumularse sobre una misma hoja. No se convierten SAS o NOX en probabilidades. Los mapas de los ejemplos son ilustrativos, sin calibración empírica.

**Tres escenarios congelados.** Optimista, base y estrés usan valores declarados de cantidades, precios y multiplicadores. No hay muestreo ni aleatoriedad. Tres trabajadores concurrentes producen el mismo resultado que la ejecución secuencial; no se promete aceleración de CPU bajo el GIL.

## Consecuencias y límites

El núcleo cuantifica costos; la política comercial, IVA y recargo CE del 40% permanecen en su capa específica. Una futura integración debe evitar agregar contingencia dos veces. Los contratos `FORGARYON-UQ-1.0.0` financiero y `FORGARYON-UQ-2.0.0` compuesto tienen namespaces distintos; tampoco equivalen al plan de coordinación del puente anterior.

La reproducción comprueba el cálculo sobre datos congelados. No autentica fuentes, certifica normas, asigna precios de mercado ni prueba rentabilidad. La viabilidad de negocio aquí significa cuantificación de recursos; ingresos, demanda y recuperación de inversión requieren modelos y evidencia adicionales.
