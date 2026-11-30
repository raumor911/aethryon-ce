import argparse
import json
import sys
from pathlib import Path
from .runtime import run, canonical


def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('Duplicate JSON key: '+k)
        out[k]=v
    return out


def forbidden_float(value):
    raise ValueError('Use quoted decimal strings: '+value)


def main():
    parser=argparse.ArgumentParser(description='AETHRYON deterministic batch runner')
    parser.add_argument('input',type=Path)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args()
    try:
        job=json.loads(args.input.read_text(encoding='utf-8'),object_pairs_hook=unique_pairs,
                       parse_float=forbidden_float,parse_constant=forbidden_float)
        result=canonical(run(job))+'\n'
    except (ValueError,KeyError,TypeError,ArithmeticError,OSError) as exc:
        print(str(exc),file=sys.stderr);return 2
    if args.output: args.output.write_text(result,encoding='utf-8')
    else: print(result,end='')
    return 0


if __name__=='__main__': sys.exit(main())
