#!/usr/bin/env python
import urllib.request
import urllib.error
import json

req = urllib.request.Request('http://127.0.0.1:8000/import', method='POST')
try:
    resp = urllib.request.urlopen(req)
    print("Success!")
    print(resp.read().decode())
except urllib.error.HTTPError as e:
    print(f'Error {e.code}')
    error_body = e.read().decode()
    print("Error response:")
    print(error_body)
