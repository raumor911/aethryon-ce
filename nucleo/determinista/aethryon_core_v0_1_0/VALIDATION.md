# Validación ejecutada — v0.1.0

- CPython 3.9.6, sin dependencias externas.
- 53 pruebas: PASS, cero fallos, cero errores.
- Cinco repeticiones idénticas del mismo JSON; dos procesos separados con PYTHONHASHSEED 1 y 99 produjeron los mismos bytes.
- Contexto decimal externo modificado: resultado idéntico.
- Controles: bandas sin huecos; signos; valores unknown; dominios inválidos; máximos y no compensación; evidencia posterior al corte; contradicciones; integridad de fuentes y referencias.
- Ejemplos contrastados: SAS máximo 20; SAS opaco 15; CFS 70.75; CCI 79.25; VCE 70.25; FCF 19.5; EVSI 4.20 bajo matriz simétrica explícita; deuda 6.52% ajustada; K8 q=2, D=100.29, L=4.5684, G=9.391.

Los controles son aritméticos y de contrato. No son backtest, calibración, prueba de utilidad causal o certificación para asignar capital. No se verificó otra versión de Python ni otro sistema operativo. Las pruebas se pueden volver a ejecutar localmente; el informe no debe confundirse con evidencia real de los escenarios sintéticos.

`test-results.txt` contiene el detalle; `validation.json` las huellas y el resumen verificable.
