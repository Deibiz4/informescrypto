"""Query Santiment using the working pattern: getMetric(metric: ...) { timeseriesData(...) { datetime value } }
"""
from informe import SANTIMENT_API_URL, santiment_headers, EXCHANGE_TO_SANTIMENT_SLUG
import requests, json
from datetime import datetime, timedelta, timezone


def main():
    slug = EXCHANGE_TO_SANTIMENT_SLUG.get('BTCUSDT')
    if not slug:
        print('No slug mapping for BTCUSDT')
        return
    to_dt = datetime.now(timezone.utc)
    from_dt = to_dt - timedelta(days=30)
    from_iso = from_dt.isoformat()
    to_iso = to_dt.isoformat()

    metrics = [
        'mvrv_usd_intraday',
        'mvrv_usd_intraday_30d',
        'mvrv_usd_30d',
        'mvrv_usd',
    ]
    for metric in metrics:
        query = ('query { getMetric(metric: "%s") { timeseriesData(from: "%s", to: "%s", interval: "1d", slug: "%s") { datetime value } } }' % (metric, from_iso, to_iso, slug))
        print('\nQuerying timeseriesData for', slug, 'metric=', metric)
        print('Query string:', query)
        r = requests.post(SANTIMENT_API_URL, json={"query": query}, headers=santiment_headers(), timeout=20)
        print('HTTP', r.status_code)
        try:
            print(json.dumps(r.json(), indent=2, ensure_ascii=False))
        except Exception:
            print(r.text)


if __name__ == '__main__':
    main()
