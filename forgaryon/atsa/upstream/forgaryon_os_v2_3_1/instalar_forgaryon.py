#!/usr/bin/env python3
"""Reconstruct a FORGARYON UTF-8 bundle. Does not execute its contents."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath

def install(bundle, destination):
    destination = Path(destination).resolve()
    if destination.exists(): raise ValueError('Choose a new destination directory')
    prepared=[]; names=set()
    for f in bundle['files']:
        name=PurePosixPath(f['path'])
        if name.is_absolute() or '..' in name.parts or not name.parts or '\\' in f['path'] or ':' in f['path']:
            raise ValueError('Unsafe bundle path')
        if str(name) in names: raise ValueError('Duplicate bundle path')
        names.add(str(name));data=f['text'].encode('utf-8')
        if hashlib.sha256(data).hexdigest()!=f['sha256']: raise ValueError('Hash mismatch: '+str(name))
        prepared.append((name,data))
    destination.mkdir(parents=True)
    for name,data in prepared:
        path=destination.joinpath(*name.parts);path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
    return {'files':len(prepared),'destination':str(destination)}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('bundle');parser.add_argument('--destination',required=True)
    args=parser.parse_args()
    try: print(json.dumps(install(json.loads(Path(args.bundle).read_text(encoding='utf-8')),args.destination)))
    except (OSError,ValueError,KeyError,TypeError) as exc: parser.exit(2,str(exc)+'\n')
