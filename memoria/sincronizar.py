#!/usr/bin/env python3
"""Trae las notas del otro arquitecto y sube solo las tuyas. Uso: python3 memoria/sincronizar.py omar-pedraza"""
import pathlib, subprocess, sys

RAIZ = pathlib.Path(__file__).resolve().parent
REPO = RAIZ.parent
sys.path.insert(0, str(REPO / 'haiku' / 'cotizador-ce' / 'scripts'))
sys.dont_write_bytecode = True
import memoria as m  # noqa: E402


def git(*a, check=True):
    r = subprocess.run(['git', '-C', str(REPO), '-c', 'core.quotepath=off', *a], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit('FALLÓ git ' + a[0] + ':\n' + r.stderr.strip() + '\nNo se borró nada. Pide ayuda.')
    return r


def main(autor):
    if autor not in m.AUTORES:
        raise SystemExit('Autor debe ser: ' + ', '.join(m.AUTORES))
    mia = f'memoria/{autor}'
    # Solo se revisan y suben tus notas.
    malas = [(f.name, m.sensibles(f.read_text(encoding='utf-8'))) for f in (RAIZ / autor).rglob('*.md')]
    malas = [x for x in malas if x[1]]
    if malas:
        raise SystemExit('NO SE SUBIÓ. Repositorio público; corrige:\n' + '\n'.join(f'- {n}: {", ".join(v)}' for n, v in malas))
    if git('diff', '--cached', '--name-only').stdout.strip():
        raise SystemExit('Hay cambios preparados a mano en git. No se tocó nada. Pide ayuda.')
    git('add', '--', mia)
    if git('diff', '--cached', '--quiet', check=False).returncode:
        git('commit', '-q', '-m', f'Memoria: notas de {m.AUTORES[autor]}')
        print('Tus notas quedaron guardadas.')
    git('pull', '--rebase', '--autostash', '-q')
    if git('log', '--oneline', '@{u}..HEAD').stdout.strip():
        r = git('push', '-q', check=False)
        if r.returncode:
            print('Se actualizó tu copia, pero NO se subieron tus notas (¿ya eres colaborador en GitHub?):\n' + r.stderr.strip())
            code = 2
        else:
            print('Tus notas ya están en GitHub.'); code = 0
    else:
        print('Nada nuevo tuyo que subir.'); code = 0
    m.main(['resumen', '--raiz', str(RAIZ)])
    return code


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
