"""Check package bytes against the frozen release manifest."""
import hashlib,json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
manifest=json.loads((root/'SHA256SUMS.json').read_text())
errors=[]
for name,expected in manifest.items():
    path=root/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:
        errors.append(name)
if errors:
    print('Integrity check FAILED: '+', '.join(errors));sys.exit(1)
print('Integrity OK: '+str(len(manifest))+' files')
