import re
from urllib.parse import urlparse

def clean(value, limit=1000):
    value = " ".join((value or "").split())
    if not value: raise ValueError("Поле обязательно для заполнения.")
    if len(value) > limit: raise ValueError(f"Максимальная длина: {limit} символов.")
    return value

def valid_url(value):
    value = clean(value, 500); parsed = urlparse(value)
    if parsed.scheme not in ("http", "https") or not parsed.netloc: raise ValueError("Укажите корректную ссылку, начинающуюся с https://")
    return value

def valid_code(value):
    value = clean(value, 32).upper()
    if not re.fullmatch(r"[A-Z0-9_-]{3,32}", value): raise ValueError("Промокод: 3–32 символа, латиница, цифры, _ или -.")
    return value

