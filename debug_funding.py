from informe import run_scan
import json
s = run_scan()
out = [{"symbol": x['symbol'], "funding": x.get('derivatives', {}).get('funding_rate')} for x in s]
print(json.dumps(out, indent=2))
