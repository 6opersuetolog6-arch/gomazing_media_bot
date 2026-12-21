import discord
import logging

log = logging.getLogger("media_team")

async def dm_user(bot, user_id: int, content: str):
    try:
        user = bot.get_user(user_id) or await bot.fetch_user(user_id)
        await user.send(content)
        return True
    except (discord.Forbidden, discord.NotFound, discord.HTTPException) as exc:
        log.warning("Не удалось отправить ЛС пользователю %s: %s", user_id, exc)
        return False
