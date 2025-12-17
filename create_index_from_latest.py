import json
from pathlib import Path
from datetime import datetime

BASE = Path(__file__).parent
latest = BASE / 'web' / 'src' / 'data' / 'latest-report.json'
if not latest.exists():
    print('latest-report.json no encontrado:', latest)
    raise SystemExit(1)

data = json.loads(latest.read_text(encoding='utf-8'))
now = datetime.now().strftime('%Y%m%d_%H%M')
md_name = f'crypto_report_{now}_fromjson.md'
reports_dir = BASE / 'reports'
reports_dir.mkdir(parents=True, exist_ok=True)
md_path = reports_dir / md_name

lines = []
lines.append(f"# Informe generado desde latest-report.json — {data.get('reportDate')}")
lines.append("")
lines.append('## Oportunidades')
lines.append("")
for op in data.get('opportunities', []):
    lines.append(f"- {op.get('symbol')} — {op.get('name')} — Precio: {op.get('price')} USD — Score: {op.get('score')}")

lines.append("")
lines.append('## Watchlist')
lines.append("")
for w in data.get('watchlist', []):
    lines.append(f"- {w.get('symbol')} — {w.get('name')} — Precio: {w.get('price')} USD — Motivo: {w.get('motivo')}")

md_path.write_text('\n'.join(lines), encoding='utf-8')
print('Markdown creado en', md_path)

# copy to web/public/reports
public_dir = BASE / 'web' / 'public' / 'reports'
public_dir.mkdir(parents=True, exist_ok=True)
dest = public_dir / md_path.name
dest.write_text(md_path.read_text(encoding='utf-8'), encoding='utf-8')
print('Copiado a', dest)

# update reports-index.json
index_path = BASE / 'web' / 'src' / 'data' / 'reports-index.json'
index_path.parent.mkdir(parents=True, exist_ok=True)
if index_path.exists():
    try:
        idx = json.loads(index_path.read_text(encoding='utf-8'))
    except Exception:
        idx = []
else:
    idx = []

op_syms = [o.get('symbol') for o in data.get('opportunities', [])]
summary = ', '.join(op_syms) if op_syms else '-'
entry = {
    'ts': datetime.now().strftime('%Y-%m-%d %H:%M'),
    'file': f'/reports/{md_path.name}',
    'title': f'Informe desde JSON - {datetime.now().strftime("%Y-%m-%d")}',
    'summary': summary,
    'opportunities': len(op_syms)
}
idx.insert(0, entry)
index_path.write_text(json.dumps(idx, ensure_ascii=False, indent=2), encoding='utf-8')
print('Índice actualizado en', index_path)
