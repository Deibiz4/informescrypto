"""List available metrics (or metrics for selector) and search for 'mvrv' related names.
"""
from informe import SANTIMENT_API_URL, santiment_headers, EXCHANGE_TO_SANTIMENT_SLUG
import requests, json


def main():
    slug = EXCHANGE_TO_SANTIMENT_SLUG.get('BTCUSDT')
    print('slug', slug)
    # Try getAvailableMetricsForSelector
    q1 = f'{{ getAvailableMetricsForSelector(selector: {{ slug: "{slug}" }}) }}'
    r1 = requests.post(SANTIMENT_API_URL, json={"query": q1}, headers=santiment_headers(), timeout=20)
    print('getAvailableMetricsForSelector HTTP', r1.status_code)
    try:
        j1 = r1.json()
        print(json.dumps(j1, indent=2, ensure_ascii=False)[:4000])
    except Exception:
        print(r1.text)

    # Try getAvailableMetrics
    q2 = '{ getAvailableMetrics }'
    r2 = requests.post(SANTIMENT_API_URL, json={"query": q2}, headers=santiment_headers(), timeout=20)
    print('\ngetAvailableMetrics HTTP', r2.status_code)
    try:
        j2 = r2.json()
        # Print filtered metrics containing mvrv
        metrics = j2.get('data', {}).get('getAvailableMetrics', [])
        mvrv = [m for m in metrics if 'mvrv' in m.lower()]
        print('Found metrics with mvrv:', len(mvrv))
        for m in mvrv[:200]:
            print(' -', m)
    except Exception:
        print(r2.text)


if __name__ == '__main__':
    main()
