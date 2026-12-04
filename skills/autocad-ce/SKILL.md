---
name: autocad-ce
description: Apoyo a AutoCAD para CE. Úsala para generar un DXF de contenedor con aberturas, exportar medidas por capa o preparar cuantificación desde un plano.
---

# AutoCAD CE
Primero pregunta versión y sistema (Windows o Mac; AutoCAD, AutoCAD LT o web) y las unidades del dibujo.

## Crear un dibujo base
1. Llena `plantillas/dibujo.json`: cada abertura con `cara`, `x_m` (desde la esquina izquierda vista de fuera), `base_m`, `ancho_m`, `alto_m`.
2. `python3 scripts/dxf_contenedor.py dibujo.json contenedor.dxf`
3. Entrega el DXF: se abre en AutoCAD y se guarda como DWG. Está en metros; al insertarlo en otro dibujo, verificar escala con una medida conocida.

## Sacar medidas de un plano
1. En AutoCAD de escritorio: `APPLOAD` con `scripts/exportar_medidas.lsp`, comando `CEMEDIDAS`, seleccionar. La versión web no carga LISP; en LT depende de la versión.
2. Adjuntar el CSV: `python3 scripts/medidas.py medidas.csv`. Genera `generadores.json` para cuantificacion.
3. Si el CSV viene de Extracción de datos, renombra columnas a `capa,tipo,longitud_m,area_m2` y confirma unidades.

## Límites
No lees DWG directamente: pide DXF, PDF o el CSV. El DXF son líneas y textos (no cotas asociativas ni bloques).
Capas propias: CE-CONTORNO, CE-ABERTURA, CE-TEXTO.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
