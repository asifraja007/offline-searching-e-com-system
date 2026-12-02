#!/usr/bin/env python
import urllib.request
import urllib.error
import json

req = urllib.request.Request('http://127.0.0.1:8000/search?q=laptop', method='GET')
try:
    resp = urllib.request.urlopen(req)
    print("Success!")
    data = json.loads(resp.read().decode())
    print(f"Found {data['count']} products")
    if data['results']:
        print(f"First result: {data['results'][0]['name']}")
except urllib.error.HTTPError as e:
    print(f'Error {e.code}')
    error_body = e.read().decode()
    print("Error response:")
    print(error_body)
