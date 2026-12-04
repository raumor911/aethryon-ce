#!/usr/bin/env python3
"""Memoria compartida de arquitectos CE: una nota por archivo, cada quien en su carpeta.

  memoria.py nueva --autor omar-pedraza --proyecto "Cafetería 20" --titulo "Medidas en sitio" \\
                   --dato largo_m=6.05 --detalle "..." --pendiente "..."
  memoria.py consultar [texto]
  memoria.py resumen          (genera RESUMEN.md para adjuntar en claude.ai)
  memoria.py revisar
Opción --raiz: carpeta de memoria (por defecto, ./memoria).
"""
import argparse, datetime, pathlib, re, sys, unicodedata

AUTORES = {'omar-pedraza': 'Omar Pedraza', 'liliana-pena': 'Liliana Peña'}
PROHIBIDO = {
    'correo': r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
    'teléfono': r'(?<![\d.$,])(?:\+?52[ -]?)?\d{2,3}[ -]?\d{3,4}[ -]?\d{4}(?![\d.,])',
    'RFC o CURP': r'(?<![A-Za-z0-9])[A-ZÑ&]{3,4}\d{6}[A-Z0-9]{3,8}(?![A-Za-z0-9])',
    'cuenta, CLABE o tarjeta': r'(?<![\d.])(?:\d[ -]?){13,18}(?![\d.])',
    'llave o contraseña': r'(?i)(ghp_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|contraseña\s*[:=]\s*\S+|password\s*[:=]\s*\S+)',
}


def clave(t):
    t = ''.join(c for c in unicodedata.normalize('NFD', t.lower()) if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def sensibles(texto):
    return [nombre for nombre, rx in PROHIBIDO.items() if re.search(rx, texto)]


def nueva(raiz, autor, proyecto, titulo, datos=(), detalle='', pendientes=(), ahora=None):
    if autor not in AUTORES:
        raise ValueError('autor debe ser: ' + ', '.join(AUTORES))
    if not clave(proyecto) or not clave(titulo):
        raise ValueError('proyecto y titulo son obligatorios')
    pares = []
    for d in datos:
        k, sep, v = d.partition('=')
        if not sep or not clave(k) or not v.strip():
            raise ValueError(f'dato inválido "{d}": usa clave=valor (si no se sabe: clave=unknown)')
        pares.append((clave(k), ' '.join(v.split())))
    ahora = ahora or datetime.datetime.now()
    lineas = ['---', f'autor: {autor}', f'proyecto: {" ".join(proyecto.split())}',
              f'fecha: {ahora:%Y-%m-%dT%H:%M:%S}', '---', f'# {" ".join(titulo.split())}', '',
              '## Datos'] + [f'- {k}: {v}' for k, v in pares] + ['', '## Detalle', detalle.strip() or '(sin detalle)',
              '', '## Pendientes'] + [f'- {p}' for p in pendientes] + ['']
    texto = '\n'.join(lineas)
    malos = sensibles(texto)
    if malos:
        raise ValueError('NO SE GUARDÓ: el repositorio es público y la nota trae ' + ', '.join(malos))
    carpeta = pathlib.Path(raiz) / autor / 'notas'
    carpeta.mkdir(parents=True, exist_ok=True)
    base = f'{ahora:%Y%m%d-%H%M%S}-{autor}-{clave(proyecto)[:30]}-{clave(titulo)[:30]}'
    ruta, n = carpeta / f'{base}.md', 2
    while ruta.exists():
        ruta, n = carpeta / f'{base}-{n}.md', n + 1
    ruta.write_text(texto, encoding='utf-8')
    return ruta


def leer(raiz):
    notas = []
    for f in pathlib.Path(raiz).glob('*/notas/*.md'):
        t = f.read_text(encoding='utf-8')
        cab = dict(re.findall(r'^(autor|proyecto|fecha): (.*)$', t, re.M))
        bloque = re.search(r'^## Datos\n(.*?)(?=^## |\Z)', t, re.M | re.S)
        datos = dict(re.findall(r'^- ([a-z0-9-]+): (.*)$', bloque.group(1), re.M)) if bloque else {}
        notas.append({'ruta': f, 'texto': t, 'datos': datos, 'autor': cab.get('autor', f.parts[-3]),
                      'proyecto': cab.get('proyecto', 'unknown'), 'fecha': cab.get('fecha', '')})
    return sorted(notas, key=lambda n: (n['fecha'], n['ruta'].name))


def disputas(notas):
    """Último valor de cada autor por proyecto y dato; si los autores difieren, se muestran ambos."""
    ult = {}
    for n in notas:
        for k, v in n['datos'].items():
            ult.setdefault((clave(n['proyecto']), k), {})[n['autor']] = (v, n['fecha'][:10])
    return {k: v for k, v in ult.items() if len({x[0] for x in v.values()}) > 1}


def consultar(raiz, texto=''):
    todas = leer(raiz)
    notas = [n for n in todas if all(p in clave(n['texto']) for p in clave(texto).split('-') if p)]
    if not notas:
        return 'Sin notas que coincidan (unknown, no significa que no exista).'
    out = []
    proyectos = {clave(n['proyecto']) for n in notas}
    d = {k: v for k, v in disputas(todas).items() if k[0] in proyectos}
    if d:
        out.append('## DATOS EN DISPUTA (no promediar: confirmar entre ambos)')
        for (p, k), v in sorted(d.items()):
            out.append(f'- {p} · {k}: ' + ' | '.join(f'{AUTORES.get(a, a)} = {x} ({f})' for a, (x, f) in sorted(v.items())))
        out.append('')
    for n in notas:
        out += [f"<!-- {n['ruta'].name} -->", n['texto'].strip(), '']
    return '\n'.join(out)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('accion', choices=['nueva', 'consultar', 'resumen', 'revisar'])
    p.add_argument('texto', nargs='?', default='')
    p.add_argument('--raiz', default='memoria')
    p.add_argument('--autor'); p.add_argument('--proyecto'); p.add_argument('--titulo')
    p.add_argument('--dato', action='append', default=[]); p.add_argument('--detalle', default='')
    p.add_argument('--pendiente', action='append', default=[])
    a = p.parse_args(argv)
    try:
        if a.accion == 'nueva':
            print('Nota creada:', nueva(a.raiz, a.autor, a.proyecto or '', a.titulo or '', a.dato, a.detalle, a.pendiente))
        elif a.accion == 'consultar':
            print(consultar(a.raiz, a.texto))
        elif a.accion == 'resumen':
            destino = pathlib.Path(a.raiz) / 'RESUMEN.md'
            destino.write_text('# Memoria compartida CE\n\n' + consultar(a.raiz) + '\n', encoding='utf-8')
            print('Resumen:', destino)
        else:
            malas = [(n['ruta'], sensibles(n['texto'])) for n in leer(a.raiz)]
            malas = [x for x in malas if x[1]]
            for r, m in malas:
                print(f'{r}: {", ".join(m)}')
            print('REVISIÓN: ' + ('FALLA' if malas else 'sin datos sensibles detectados'))
            return 2 if malas else 0
    except (ValueError, OSError) as e:
        print(e); return 2
    return 0


if __name__ == '__main__':
    sys.exit(main())
