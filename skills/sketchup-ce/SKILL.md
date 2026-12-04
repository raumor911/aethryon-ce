---
name: sketchup-ce
description: Apoyo a SketchUp para CE. Úsala para generar el modelo base de un contenedor con aberturas, exportar áreas por etiqueta o preparar el modelado y las vistas.
---

# SketchUp CE
Primero pregunta versión (Pro, Make o web). **Los scripts Ruby necesitan SketchUp de escritorio**; la versión web no los ejecuta.

## Crear el modelo base
1. Llena `plantillas/dibujo.json` (mismo formato que en AutoCAD).
2. `python3 scripts/ruby_contenedor.py dibujo.json contenedor.rb`
3. En SketchUp: abre un archivo nuevo, Ventana → Consola Ruby, `load 'ruta/contenedor.rb'`. Se deshace con un solo Deshacer.

## Sacar áreas
1. Seleccionar y `load 'ruta/exportar_medidas.rb'`.
2. `python3 scripts/medidas.py medidas.csv` → `generadores.json` para cuantificacion.

## Límites
No abres archivos .skp. El modelo son superficies sin espesor ni corrugado, para volumetría. Para materiales, escenas y render usa el brief 3D de entregables.
Revisa cualquier script antes de ejecutarlo y trabaja sobre una copia del modelo.

## Reglas comunes
- Lo que no se sabe es `unknown`; no es cero y no se inventa.
- Distingue dato medido, dicho por el cliente y supuesto.
- Nada se envía ni se compromete sin decisión de una persona de CE.
- No es dictamen estructural, eléctrico ni normativo; eso lo firma quien tenga la competencia.
- Repositorio público: sin contactos, RFC, cuentas ni contraseñas.
