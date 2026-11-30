# ADR-003 — Perfiles históricos y evaluación modular interoperable

Estado: aceptado para DRAFT experimental, entrega 0.3.1. Fecha: 29 octubre 2026.

## Decisión

Separar datos históricos, calibración técnica, política comercial y revisión. El núcleo no incorpora precios ni rendimientos por dominio. `calibration_context` contiene perfil versionado, evidencia con hash, alcance, vigencia, parámetros y asignaciones explícitas. El esquema y motor rechazan contexto incompleto, hash alterado y dominio incompatible.

El replay histórico admite tasas heterogéneas por partida mediante referencias a parámetros de utilidad. ATSA requiere 8% para AA01, CAN01 y CAN02, 20% para las demás adecuaciones y exclusión comercial de contenedor, carga y flete. La tasa de indirectos se conserva como razón exacta 152.87/2906.18; no se ajusta el total con factores residuales.

El puente AF-INTEROP-0.1.0 conserva su contrato congelado: recibe proyecto nativo 2.3.0 de escenario, no acepta replay ni calibration_context. La integración de esta entrega se realiza mediante el expediente ATSA y `evaluate_atsa.py`: valida el perfil, reproduce el histórico y construye un escenario independiente con costos agregados documentados, indirectos calibrados, financiamiento histórico fijo y recargo CE 40% sobre costo completo. Sus solicitudes/resultados se enlazan por hashes y se guardan. No es una modificación del contrato universal del puente ni una API general de conversión automática.

Las puntuaciones SAS del control son supuestos de ensayo. NOX no determina precios ni reservas. Solo una reserva con importe y evidencia explícitos puede transferirse. Cambiar NOX no modifica el presupuesto. El ensayo histórico usa `case_kind=synthetic` porque el puente 0.1.0 solo admite live/synthetic y no debe presentar este ejercicio como una nueva oferta vigente.

## Consecuencias

Se mantienen fórmulas y paquetes originales. Reproducir una cotización no demuestra precisión predictiva ni capacidad productiva. Coffee B y ATSA son dos proyectos históricos distintos, pero ambos se usan para ajustar sus respectivos perfiles: no existe todavía validación fuera de muestra. El perfil de ATSA no habilita nuevos proyectos por similitud nominal.

Los residuos de centavos, contradicciones de alcance y discrepancias detalle/resumen se conservan. M02C requiere revisión técnica, M09 necesita costos ejecutados y M10 recibe únicamente un handoff interno. Un resultado REVIEW no autoriza cotización firme, envío ni compra.

## Flujo para futuros proyectos modulares

1. AETHRYON delimita objetivo, ubicación, uso, geometría, restricciones y evidencia; separa hechos de supuestos.
2. Seleccionar perfil compatible y vigente para el alcance. Si falta evidencia, mantener pendiente y solicitarla; no trasladar rendimientos del replay.
3. FORGARYON desarrolla cantidades, recetas y precios actuales; valida unidades, cobertura, diseño y M02C.
4. Aplicar política comercial vigente y reservas documentadas sin duplicación; registrar cuatro revisiones y compuertas.
5. Ejecutar y conservar entrada, perfil, motores, corte, resultado y hashes. Cambios producen nueva revisión.
6. Mantener REVIEW/WAITING_DATA/BLOCKED hasta resolver sus causas. Preparar M10 solo con el estado y alcance que correspondan.
7. Conciliar ejecutado en M09; recién entonces estimar rendimientos y medir error en proyectos reservados para validación.
