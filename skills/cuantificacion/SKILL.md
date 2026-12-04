---
name: cuantificacion
description: Números generadores de obra para CE (áreas, muros, perímetros, marcos y longitudes). Úsala al cuantificar planos o medidas antes de cotizar.
---

# Cuantificación
1. Llena `plantillas/generadores.json` y corre `python3 scripts/generadores.py generadores.json`.
2. Tipos: `area` (length, width), `walls` (length, width, height, openings en m²), `perimeter` (width, height), `three_sides` (width, height), `sum_lengths` (lengths), `manual` (value, unit).
3. Metros siempre. Cada renglón con su `origen` (plano, medida, supuesto).
4. Sin desperdicio: se declara aparte y no se duplica con el de la receta.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
