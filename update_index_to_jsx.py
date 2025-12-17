from pathlib import Path
import json

BASE = Path(__file__).parent
index_path = BASE / 'web' / 'src' / 'data' / 'reports-index.json'
reports_dir = BASE / 'reports'
public_dir = BASE / 'web' / 'public' / 'reports'

if not index_path.exists():
    print('No index file found:', index_path)
    raise SystemExit(1)

idx = json.loads(index_path.read_text(encoding='utf-8'))
changed = False
for entry in idx:
    f = entry.get('file','')
    if not f.startswith('/reports/'):
        continue
    name = f[len('/reports/'):]
    stem = Path(name).stem
    jsx_name = stem + '.jsx'
    jsx_path = reports_dir / jsx_name
    if jsx_path.exists():
        # copy jsx to public
        public_dir.mkdir(parents=True, exist_ok=True)
        dest = public_dir / jsx_name
        dest.write_text(jsx_path.read_text(encoding='utf-8'), encoding='utf-8')
        entry['file'] = f'/reports/{jsx_name}'
        changed = True
        print('Updated entry to jsx for', name)

if changed:
    index_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding='utf-8')
    print('Index updated at', index_path)
else:
    print('No changes made')
