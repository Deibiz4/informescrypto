"""
debug_signals.py

Small utility to print key signal fields per symbol for quick tuning.
"""
from informe import run_scan
import json


def main():
    states = run_scan()
    rows = []
    for s in states:
        row = {
            "symbol": s.get("symbol"),
            "price_d": s.get("prices", {}).get("price_d"),
            "dist_sma20_pct": s.get("derived", {}).get("dist_sma20_pct"),
            "rsi_4h": s.get("ta", {}).get("rsi_4h"),
            "funding_rate": s.get("derivatives", {}).get("funding_rate"),
            "mvrv_30d_mean": s.get("onchain", {}).get("mvrv_30d_mean"),
            "mvrv_30d_last": s.get("onchain", {}).get("mvrv_30d_last"),
            "flags": s.get("flags", {}),
        }
        rows.append(row)

    print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
