#!/usr/bin/env python3
"""Example Dealer Management System (DMS) client for the Apex Motors REST API.

    export APEX_URL=http://localhost:8069 APEX_API_KEY=<odoo api key>
    python3 dms_client.py models
    python3 dms_client.py vehicle WAPX1MFG0TS100001
    python3 dms_client.py order "City Motors Dealership" VH-S1-PET 2 DMS-0042
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get('APEX_URL', 'http://localhost:8069').rstrip('/') + '/api/v1/automotive'
KEY = os.environ.get('APEX_API_KEY')


def request(method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={
        'Authorization': f'Bearer {KEY}', 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read())
    except urllib.error.HTTPError as err:
        raw = err.read() or b'{}'
        try:
            return err.code, json.loads(raw)
        except ValueError:  # e.g. Odoo's HTML page for 401 Unauthorized
            return err.code, {'error': err.reason}


def main(argv):
    if not KEY:
        raise SystemExit('Set APEX_API_KEY')
    cmd = argv[1] if len(argv) > 1 else 'models'
    if cmd == 'models':
        status, data = request('GET', '/models')
    elif cmd == 'vehicles':
        status, data = request('GET', '/vehicles' + (f'?status={argv[2]}' if len(argv) > 2 else ''))
    elif cmd == 'vehicle':
        status, data = request('GET', f'/vehicles/{argv[2]}')
    elif cmd == 'order':
        dealer, code, qty = argv[2], argv[3], float(argv[4])
        ref = argv[5] if len(argv) > 5 else None
        status, data = request('POST', '/dealer-orders',
                               {'dealer': dealer, 'reference': ref, 'lines': [{'model_code': code, 'quantity': qty}]})
    else:
        raise SystemExit(__doc__)
    print(status)
    print(json.dumps(data, indent=2))


if __name__ == '__main__':
    main(sys.argv)
