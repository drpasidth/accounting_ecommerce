#!/usr/bin/env python3
import json
import urllib.request

url = 'https://webhook.psevolution.org/webhook/accounting-ai'
payload = {
    'message': 'ping test from server',
    'system_prompt': 'test',
    'tenant': {'slug': 'pasidthdr', 'name': 'test'},
    'user': {'username': 'test', 'is_superuser': False},
    'accounts': [],
}
req = urllib.request.Request(
    url,
    data=json.dumps(payload).encode('utf-8'),
    headers={'Content-Type': 'application/json', 'Accept': 'application/json'},
    method='POST',
)
try:
    with urllib.request.urlopen(req, timeout=30) as response:
        print('OK', response.status, response.read()[:500])
except Exception as exc:
    print('ERR', exc)
