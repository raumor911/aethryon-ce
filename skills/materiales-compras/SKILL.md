---
name: materiales-compras
description: Especificación de materiales, comparativo de proveedores y requisición para CE. Úsala al elegir materiales, comparar cotizaciones de proveedores o preparar compras.
---

# Materiales y compras
1. Primero la especificación obligatoria (propiedad, valor, cómo se comprueba). Lo que no la cumple no se compara.
2. Llena `plantillas/comparativo.json` y corre `python3 scripts/comparativo.py comparativo.json`.
3. `base`: net (sin IVA) o gross (con IVA). `contenido`: unidades que trae la presentación. Flete desconocido: `null`.
4. El más barato no es la recomendación: reporta vigencia, entrega, garantía y mantenimiento.
5. Requisición con `plantillas/requisicion.md`. Comprar requiere autorización.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
