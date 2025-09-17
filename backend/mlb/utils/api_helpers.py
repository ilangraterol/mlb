import json, urllib.request, hashlib
from django.utils import timezone

API = "https://statsapi.mlb.com"

GREEN = '\033[92m'; YELLOW = '\033[93m'; RED = '\033[91m'; BLUE = '\033[94m'; RESET = '\033[0m'

def fetch_api(endpoint):
    url = API + endpoint
    with urllib.request.urlopen(url) as r:
        return json.loads(r.read().decode("utf-8"))

def h(data):
    # Trunca a 32 para que quepa en tu BaseModel actual (si cambias a 64 puedes quitar el [:32])
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode("utf-8")).hexdigest()[:32]
