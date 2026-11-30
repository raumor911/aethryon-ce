"""Fixed local subprocess target. Input cannot select modules, paths or commands."""
import json
from decimal import Context, localcontext, ROUND_HALF_EVEN
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
request = json.loads(sys.stdin.read())
try:
    if request['engine'] == 'aethryon':
        sys.path.insert(0, str(ROOT / 'vendor' / 'aethryon'))
        from aethryon.runtime import run
        result = run(request['payload'])
    elif request['engine'] == 'forgaryon':
        sys.path.insert(0, str(ROOT / 'vendor' / 'forgaryon'))
        from forgaryon_claude import execute
        # Freeze the inherited native default precision; do not change its formulas.
        with localcontext(Context(prec=28, rounding=ROUND_HALF_EVEN)):
            result = execute('calculate', {'project': request['payload']})
    else:
        raise ValueError('Unknown engine')
    print(json.dumps({'ok': True, 'result': result}, ensure_ascii=False, allow_nan=False))
except (ValueError, KeyError, TypeError, OSError, ArithmeticError) as exc:
    print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False))
