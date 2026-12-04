---
name: obra-planeacion
description: Cronograma con ruta crítica, bitácora, control de cambios y entrega de obra para CE. Úsala al planear producción, dar seguimiento en taller u obra, registrar cambios o entregar.
---

# Planeación y obra
1. Cronograma: llena `plantillas/plan.json` y corre `python3 scripts/cronograma.py plan.json`. Duraciones en días hábiles, con quién las estimó.
2. `dias_habiles`: 0 lunes … 6 domingo. No considera festivos ni cuadrillas compartidas.
3. Bitácora, cambio de alcance y entrega: usa las plantillas.
4. Un cambio no se ejecuta sin su efecto en costo y plazo y su aceptación. Recalcula el precio con cotizador-ce.
5. Un avance sin evidencia es "reportado", no "verificado".

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
