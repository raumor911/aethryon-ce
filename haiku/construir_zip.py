"""Regenera haiku/cotizador-ce.zip. Uso: python3 haiku/construir_zip.py"""
import pathlib, zipfile
raiz = pathlib.Path(__file__).resolve().parent
with zipfile.ZipFile(raiz / 'cotizador-ce.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for f in sorted((raiz / 'cotizador-ce').rglob('*')):
        if f.is_file() and '__pycache__' not in f.parts and f.name != '.DS_Store':
            info = zipfile.ZipInfo(str(f.relative_to(raiz)), (2026, 12, 4, 0, 0, 0))
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(info, f.read_bytes())
print('ok')
