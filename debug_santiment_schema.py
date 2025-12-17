"""Query GraphQL introspection for Santiment to list available RootQueryType and Metric fields.
"""
from informe import SANTIMENT_API_URL, santiment_headers
import requests, json


def introspect(type_name: str):
    q = '{ __type(name: "%s") { name fields { name args { name type { name kind ofType { name kind } } } } } }' % type_name
    r = requests.post(SANTIMENT_API_URL, json={"query": q}, headers=santiment_headers(), timeout=20)
    print(f"Introspection for {type_name}: HTTP {r.status_code}")
    try:
        print(json.dumps(r.json(), indent=2, ensure_ascii=False))
    except Exception:
        print(r.text)


if __name__ == '__main__':
    introspect('RootQueryType')
    introspect('Metric')
