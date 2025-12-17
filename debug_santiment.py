"""debug_santiment.py

Quick script to query Santiment GraphQL for mvrv_usd_intraday for debugging.
Prints HTTP status, raw text and parsed JSON for inspection.
"""
import os
import json
import requests
from informe import SANTIMENT_API_URL, santiment_headers, EXCHANGE_TO_SANTIMENT_SLUG


def query_slug(slug: str):
    to_dt = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)
    from_dt = to_dt - __import__('datetime').timedelta(days=30)
    from_iso = from_dt.isoformat()
    to_iso = to_dt.isoformat()

    query = (
        "query Metric($slug: String!, $metric: String!, $from: DateTime!, $to: DateTime!, $interval: String!) {"
        " getMetricTimeseriesData(slug: $slug, metric: $metric, from: $from, to: $to, interval: $interval) { datetime value } }"
    )
    variables = {
        "slug": slug,
        "metric": "mvrv_usd_intraday",
        "from": from_iso,
        "to": to_iso,
        "interval": "1d",
    }
    body = {"query": query, "variables": variables}
    print(f"\nQuerying Santiment for slug={slug} from={from_iso} to={to_iso}")
    try:
        r = requests.post(SANTIMENT_API_URL, json=body, headers=santiment_headers(), timeout=20)
    except Exception as e:
        print("Request failed:", e)
        return
    print("HTTP status:", r.status_code)
    txt = None
    try:
        txt = r.text
        print("Raw response text:\n", txt)
    except Exception:
        print("No response text")
    try:
        j = r.json()
        print("Parsed JSON:\n", json.dumps(j, indent=2, ensure_ascii=False))
    except Exception:
        print("Response not JSON")


def main():
    key = os.getenv('SANTIMENT_API_KEY')
    print('SANTIMENT_API_KEY present:', bool(key))
    # Test for bitcoin and ethereum if mapping exists
    for symbol, slug in [('BTCUSDT', EXCHANGE_TO_SANTIMENT_SLUG.get('BTCUSDT')),
                         ('ETHUSDT', EXCHANGE_TO_SANTIMENT_SLUG.get('ETHUSDT'))]:
        if not slug:
            print(f"No slug for {symbol}")
            continue
        query_slug(slug)


if __name__ == '__main__':
    main()
