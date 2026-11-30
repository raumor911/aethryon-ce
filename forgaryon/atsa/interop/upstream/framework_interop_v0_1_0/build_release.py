"""Maintainer only. Freeze executable dependencies before validation and packaging."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
files={}
for folder in ('bridge','schemas','vendor'):
    for p in sorted((ROOT/folder).rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc':
            files[str(p.relative_to(ROOT))]=hashlib.sha256(p.read_bytes()).hexdigest()
(ROOT/'LOCK.json').write_text(json.dumps({'bridge_version':'0.1.0','files':files},indent=2)+'\n')
print('Locked',len(files),'files')
