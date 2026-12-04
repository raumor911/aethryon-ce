"""python3 ruby_contenedor.py dibujo.json contenedor.rb — modelo de superficies para SketchUp de escritorio."""
import json, pathlib, sys
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.append(str(AQUI if (AQUI / 'geometria.py').exists() else AQUI.parents[1] / 'compartido'))
from geometria import modelo, limpio, Falta, CARAS


def punto(cara, u, v, L, A, H):
    """(u, v) de la cara vista desde fuera -> (x, y, z) del modelo."""
    return {'lateral-1': (u, 0, v), 'lateral-2': (L - u, A, v), 'cabecera-1': (0, A - u, v),
            'cabecera-2': (L, u, v), 'techo': (u, v, H), 'piso': (u, A - v, 0)}[cara]


def ruby(p):
    L, A, H, caras = modelo(p)

    def rect(cara, x, y, w, h):
        pts = [punto(cara, *uv, L, A, H) for uv in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))]
        return '[' + ', '.join('[%.4f.m, %.4f.m, %.4f.m]' % q for q in pts) + ']'

    out = ['# CE preliminar: superficies sin espesor, medidas nominales ISO. No apto para fabricacion.',
           'model = Sketchup.active_model', "model.start_operation('Contenedor CE', true)", 'begin',
           '  base = model.active_entities.add_group', "  base.name = 'Contenedor CE preliminar'"]
    for i, nombre in enumerate(CARAS):
        c = caras[nombre]
        out += [f'  g = base.entities.add_group', f"  g.name = '{nombre}'",
                f"  g.layer = model.layers.add('CE-{nombre.upper()}')",
                f"  g.entities.add_face({rect(nombre, 0, 0, c['w'], c['h'])})"]
        for o in c['huecos']:
            out += [f"  # abertura: {limpio(o['nombre'])}", f"  g.entities.add_face({rect(nombre, o['x'], o['y'], o['w'], o['h'])}).erase!"]
    out += ['  model.commit_operation', 'rescue StandardError => e', '  model.abort_operation',
            '  UI.messagebox("No se creo el modelo: #{e.message}")', 'end', '']
    return '\n'.join(out), caras


def main(entrada, salida):
    try:
        codigo, _ = ruby(json.loads(pathlib.Path(entrada).read_text(encoding='utf-8')))
    except (Falta, ValueError, OSError) as ex:
        print('NO SE GENERÓ. Falta o está mal:', ex); return 2
    pathlib.Path(salida).write_text(codigo, encoding='utf-8')
    print('Script creado:', salida)
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:3]))
