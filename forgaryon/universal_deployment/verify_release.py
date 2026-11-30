"""Verify every frozen delivery file against SHA256SUMS.json; no writes."""
import hashlib
import json
from pathlib import Path

def verify():
    root=Path(__file__).resolve().parent
    manifest=json.loads((root/'SHA256SUMS.json').read_text(encoding='utf-8'))
    for name,expected in manifest.items():
        path=root/name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
            raise ValueError('Integrity mismatch: '+name)
    print('PASS:',len(manifest),'frozen files')

if __name__=='__main__':verify()
