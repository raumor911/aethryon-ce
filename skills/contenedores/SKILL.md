---
name: contenedores
description: Datos nominales y cortes de contenedores marítimos para diseño preliminar en CE. Úsala con contenedores de 20 o 40 pies, aberturas, puertas, ventanas, cortes o refuerzos.
---

# Contenedores
1. Medidas nominales ISO en `datos/contenedores.json`. **Siempre confirmar en la unidad real** (deformación, corrosión, variante).
2. Aberturas: llena `plantillas/aberturas.json` y corre `python3 scripts/aberturas.py aberturas.json`.
3. Toda abertura, apilado, voladizo, izaje o carga en techo requiere revisión estructural firmada. No decidas si "no necesita refuerzo".
4. Caso `A` (sin refuerzo adicional) o `B` (refuerzo por despiece) solo si hay base técnica declarada; si no, `unknown`.
5. Preguntar: historial de carga y químicos del contenedor, estado del piso y pintura, corrosión, esquinas.
6. Corte, refuerzo, sello, botaguas y marco se cotizan una sola vez cada uno: revisar que un precio no los incluya ya.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
