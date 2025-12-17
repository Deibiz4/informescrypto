"""Try several candidate GraphQL queries against Santiment to discover the correct field/signature.
Prints result for each attempt.
"""
from informe import SANTIMENT_API_URL, santiment_headers, EXCHANGE_TO_SANTIMENT_SLUG
import json
import requests
from datetime import datetime, timedelta, timezone


def run_query(body):
    try:
        r = requests.post(SANTIMENT_API_URL, json=body, headers=santiment_headers(), timeout=20)
    except Exception as e:
        print("Request failed:", e)
        return
    print("HTTP", r.status_code)
    try:
        print(json.dumps(r.json(), indent=2, ensure_ascii=False))
    except Exception:
        print(r.text)


def main():
    slug = EXCHANGE_TO_SANTIMENT_SLUG.get('BTCUSDT')
    if not slug:
        print('No slug mapping for BTCUSDT')
        return
    to_dt = datetime.now(timezone.utc)
    from_dt = to_dt - timedelta(days=30)
    from_iso = from_dt.isoformat()
    to_iso = to_dt.isoformat()

    candidates = []
    # Candidate 1: getMetricTimeseriesData (we tried this already, but include for completeness)
    candidates.append({
        "query": "query($slug: String!, $metric: String!, $from: DateTime!, $to: DateTime!, $interval: String!){ getMetricTimeseriesData(slug:$slug, metric:$metric, from:$from, to:$to, interval:$interval){ datetime value } }",
        "variables": {"slug": slug, "metric": "mvrv_usd_intraday", "from": from_iso, "to": to_iso, "interval": "1d"}
    })

    # Candidate 2: getMetric with slug param
    candidates.append({
        "query": f"{{ getMetric(metric:\"mvrv_usd_intraday\", slug:\"{slug}\", from:\"{from_iso}\", to:\"{to_iso}\", interval:\"1d\") {{ datetime value }} }}"
    })

    # Candidate 3: getMetric with selector object
    candidates.append({
        "query": f"{{ getMetric(metric:\"mvrv_usd_intraday\", selector: {{slug:\"{slug}\"}}, from:\"{from_iso}\", to:\"{to_iso}\", interval:\"1d\") {{ datetime value }} }}"
    })

    # Candidate 4: getLatestMetricData
    candidates.append({
        "query": f"{{ getLatestMetricData(metric:\"mvrv_usd_intraday\", selector: {{slug:\"{slug}\"}}) {{ datetime value }} }}"
    })

    # Candidate 5: getMetric with only metric and selector
    candidates.append({
        "query": f"{{ getMetric(metric:\"mvrv_usd_intraday\", selector: {{slug:\"{slug}\"}}) {{ datetime value }} }}"
    })

    for i, c in enumerate(candidates, 1):
        print('\n--- Candidate', i, '---')
        run_query(c)


if __name__ == '__main__':
    main()
