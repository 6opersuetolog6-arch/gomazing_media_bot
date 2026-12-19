import json
from datetime import datetime

def dump(data): return json.dumps(data, ensure_ascii=False)
def load(data):
    try: return json.loads(data)
    except (TypeError, json.JSONDecodeError): return {}
def dt(value):
    try: return datetime.fromisoformat(value).strftime("%d.%m.%Y %H:%M UTC")
    except (TypeError, ValueError): return str(value)

