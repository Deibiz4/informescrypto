"""Inspect RootQueryType to find fields that return `Metric`.
"""
from informe import SANTIMENT_API_URL, santiment_headers
import requests, json

q = '{ __type(name: "RootQueryType") { fields { name type { name kind ofType { name kind ofType { name } } } args { name } } } }'
resp = requests.post(SANTIMENT_API_URL, json={"query": q}, headers=santiment_headers(), timeout=20)
data = resp.json().get('data', {}).get('__type', {}).get('fields', [])
for f in data:
    t = f.get('type', {})
    # dig for nested ofType until we get a name
    def find_name(type_obj):
        if not type_obj:
            return None
        if type_obj.get('name'):
            return type_obj.get('name')
        return find_name(type_obj.get('ofType'))

    ret_name = find_name(t)
    if ret_name == 'Metric' or (isinstance(ret_name, str) and 'Metric' in ret_name):
        print('field', f.get('name'), 'returns', ret_name, 'args:', [a.get('name') for a in f.get('args', [])])

print('\nAll root fields (name -> return type):')
for f in data:
    ret_name = find_name(f.get('type'))
    print(f"{f.get('name')} -> {ret_name}")
