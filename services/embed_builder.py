import discord
from config import settings
COLOR = discord.Color.from_rgb(64, 224, 208)
def embed(title, description=None):
    e = discord.Embed(title=title, description=description, color=COLOR)
    if settings.logo_url: e.set_thumbnail(url=settings.logo_url)
    e.set_footer(text="GOMAZING 2.0 • MEDIA")
    return e
