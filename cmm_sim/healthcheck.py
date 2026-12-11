# cmm_sim/healthcheck.py

import urllib.request
import json

with urllib.request.urlopen("http://127.0.0.1:8000", timeout=3) as response:
    data = json.loads(response.read())
    assert data == {"status": "register online"}
