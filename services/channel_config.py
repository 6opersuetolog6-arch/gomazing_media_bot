import re
import discord

CHANNELS = {
    "media_applications": "Заявки на медиа",
    "information": "Информация",
    "regulation": "Регламент",
    "reports": "Отчёты",
    "logs": "Логи",
    "salary": "Зарплаты",
    "help": "Помощь",
    "promo": "Промокоды",
    "archive": "Архив",
    "tasks": "Задания",
}


def parse_channel_id(value: str):
    value = (value or "").strip()
    if not value:
        return None
    if value in {"0", "-", "нет", "очистить"}:
        return 0
    match = re.fullmatch(r"(?:<#)?(\d{15,22})>?", value)
    if not match:
        raise ValueError("Укажите ID канала или упоминание вида #канал.")
    return int(match.group(1))


async def set_channel(bot, guild, key: str, channel_id: int):
    if key not in CHANNELS:
        raise ValueError("Неизвестный тип канала.")
    if channel_id:
        channel = guild.get_channel(channel_id)
        if channel is None:
            try:
                channel = await bot.fetch_channel(channel_id)
            except (discord.NotFound, discord.Forbidden, discord.HTTPException):
                channel = None
        if not isinstance(channel, (discord.TextChannel)) or channel.guild.id != guild.id:
            raise ValueError(f"Канал «{CHANNELS[key]}» не найден на этом сервере или не является текстовым.")
    await bot.db.execute(
        "INSERT INTO config(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
        (f"channel_{key}", str(channel_id)),
    )
    if channel_id:
        overwrite = discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True,
            embed_links=True,
            attach_files=True,
            manage_messages=True,
            manage_channels=True,
        )
        for role_id in bot.settings.admin_role_ids:
            role = guild.get_role(role_id)
            if role:
                await channel.set_permissions(role, overwrite=overwrite, reason="GOMAZING leadership access")


async def get_channel(bot, guild, key: str):
    if guild is None:
        return None
    row = await bot.db.fetchone("SELECT value FROM config WHERE key=?", (f"channel_{key}",))
    if not row:
        return None
    try:
        channel_id = int(row["value"])
    except (TypeError, ValueError):
        return None
    if not channel_id:
        return None
    channel = guild.get_channel(channel_id)
    if channel is None:
        try:
            channel = await bot.fetch_channel(channel_id)
        except (discord.NotFound, discord.Forbidden, discord.HTTPException):
            return None
    return channel if isinstance(channel, (discord.TextChannel)) and channel.guild.id == guild.id else None
