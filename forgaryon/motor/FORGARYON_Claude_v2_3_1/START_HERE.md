# Compatibilidad Claude 2.3.1

Para Claude empieza por USAR_EN_CLAUDE.md y CLAUDE.md. Usa forgaryon_claude.py como interfaz; núcleo 2.3.0.

# FORGARYON OS 2.3.0

Leer primero el manual v2.3 y `regulatory_rules.json`. M02C recibe uso, procesos, riesgos, municipio, normas revisadas y opciones de material. Devuelve PASS, REVIEW o BLOCKED, con trazabilidad. Para proyectos nuevos usar schema_version 2.3.0. Un estado REVIEW permite presupuesto provisional E3; un fallo técnico explícito bloquea el cálculo. E5 exige PASS, además de todas las reglas v2.2. La salida es un tamiz de requisitos y evidencias, no un dictamen legal, licencia ni firma de proyecto.

Materiales: primero comprobar propiedades obligatorias y enlace a partida/precio; después comparar costo instalado y mantenimiento en un horizonte declarado. El menor costo de ciclo de vida entre elegibles es una recomendación económica, no un juicio absoluto. Los requisitos locales se mantienen pendientes hasta verificar municipio y sitio. Ejemplo `compliance_examples/cafe_project.json` muestra un estado REVIEW deliberado.

v2.2 aporta comparación presupuestal; v2.1 aporta calibración y recargo de 40%; v2.0 arquitectura. Los proyectos heredados 2.0 a 2.2 siguen siendo reproducibles y no adquieren una certificación normativa retrospectiva.

## Comparación de presupuesto

Usar budget, budget_basis net/gross y estimate_stage preliminary/final_quote. El motor conserva siempre el precio completo. Calcula desviación frente al presupuesto del cliente y bandas ±15% y ±5%, respectivamente. Presupuesto positivo; igual base fiscal. Las bandas no prueban precisión predictiva.

`python engine.py budget_examples/base_project.json --output resultado_base.json`

Ejemplo hipotético B=$180,000 con IVA sobre costos históricos: precio base $205,529.51 (+14.1831%). Alternativa sin plataforma declarada opcional para el ejemplo: $178,598.89 (-0.7784%). Ahorro $26,930.62. No es oferta vigente ni implica que esa plataforma fuera opcional en la cotización original.

`python engine.py budget_examples/alternative_project.json --output resultado_alternativa.json`

budget.compare_alternative(base,candidate,run) recalcula ambas entradas. Protege essential_coverage y verifica misma política y base de comparación. El agente clasifica requisitos, explica causas, construye alternativas y registra aceptación real. No eliminar elementos técnicos necesarios ni reducir el 40% para encajar. Solo cambia el alcance con explicación y aceptación.

## Emisión

Entradas 2.2 requieren etapa final_quote, presupuesto conocido y precio no superior a 1.05B, además de las aprobaciones previas de diseño/precios/responsable. Si supera B dentro de ese límite, budget_overrun_approval debe reflejar aceptación real. Más de +5% queda como propuesta fuera de banda. Una revisión real del presupuesto requiere nueva versión, no ocultar el exceso. Precios bajo banda deben revisarse por omisiones y conservarse si el ahorro es válido.

## Núcleo y antecedentes

Python 3 sin dependencias externas. Para repetir las pruebas del paquete: `python -m unittest discover -p 'test_*.py' -v`. El esquema es parcial; manual y motor completan validaciones. Conectores Drive/web los aporta el agente; no están instalados en este paquete.

calibration conserva la reproducción histórica de el cliente histórico ($162,710.49) y el escenario 40% sobre costo completo. Los snapshots conservan versiones anteriores; no tratarlos como plantillas actuales. No hay validación empírica del error máximo 5% para proyectos nuevos. Un Word por sí solo no crea acceso a herramientas.
