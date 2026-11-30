import argparse
import json
from pathlib import Path
import sys
from .runtime import dispatch, canonical, loads, verify_install

def main():
    p = argparse.ArgumentParser(description='AETHRYON–FORGARYON offline bridge 0.1.0')
    p.add_argument('input', nargs='?')
    p.add_argument('--output')
    p.add_argument('--verify', action='store_true')
    args = p.parse_args()
    if args.verify:
        print(json.dumps({'status': 'PASS', 'lock_sha256': verify_install()})); return 0
    if not args.input: p.error('Input required')
    raw = Path(args.input).read_text(encoding='utf-8')
    out = dispatch('framework_interop_execute', {'request_json': raw})
    text = canonical(out) + '\n'
    if args.output:
        # Exclusive create: a revision or retry cannot silently overwrite an older run.
        with Path(args.output).open('x', encoding='utf-8') as f: f.write(text)
    else: print(text, end='')
    return 0 if out['ok'] else 2

if __name__ == '__main__': sys.exit(main())
