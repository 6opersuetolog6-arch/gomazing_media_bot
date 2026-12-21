import re
from urllib.parse import urlparse
import discord

COLOR = discord.Color.from_rgb(25, 32, 38)
TIFFANY = discord.Color.from_rgb(64, 224, 208)
GOLD = discord.Color.from_rgb(200, 164, 93)
FOOTER = "MEDIA TEAM • СИСТЕМА УПРАВЛЕНИЯ"

def premium_embed(title, description=None, color=TIFFANY):
    e = discord.Embed(title=title, description=description, color=color, timestamp=discord.utils.utcnow())
    e.set_footer(text=FOOTER)
    return e

def valid_url(value: str) -> bool:
    try:
        p = urlparse(value.strip())
        return p.scheme in {"http", "https"} and bool(p.netloc) and "." in p.netloc
    except Exception:
        return False

def valid_age(value: str) -> bool:
    return value.isdigit() and 14 <= int(value) <= 99

def normalize_platform(value: str):
    key = value.strip().lower()
    mapping = {"twitch": "twitch", "youtube": "youtube", "ютуб": "youtube", "тик ток": "tiktok", "tiktok": "tiktok"}
    return mapping.get(key)

def staff_allowed(member, role_ids):
    return any(role.id in role_ids for role in member.roles)

def clip(text, limit=900):
    return text if len(text) <= limit else text[:limit-3] + "..."
