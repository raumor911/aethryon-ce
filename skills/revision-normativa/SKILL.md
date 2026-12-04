---
name: revision-normativa
description: Lista trazable de normas y trámites por verificar en proyectos de CE en México. Úsala al preguntar qué permisos, NOM, protección civil o requisitos aplican a un proyecto.
---

# Revisión normativa preliminar
1. Pregunta municipio, estado, usos, procesos y riesgos.
2. `python3 scripts/normativa.py --municipio X --estado Y --tag food_service --tag electrical_installation`
   Etiquetas: food_preparation, beverage_preparation, food_service, water_for_consumption, electrical_installation, workplace.
3. El resultado es una lista de pendientes. **Nada queda cumplido** por aparecer aquí.
4. La lista incluida es parcial (corte 2026-10-28). Reglamento de construcción, uso de suelo, accesibilidad, gas y otras se investigan con la autoridad. Si buscas en la web, cita fuente y fecha.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
