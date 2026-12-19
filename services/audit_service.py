import logging
from utils.constants import now
from utils.helpers import dump
class AuditService:
    def __init__(self, bot): self.bot=bot
    async def record(self, action, actor_id=None, subject_id=None, details=None):
        db=self.bot.db
        cur = await db.execute("INSERT INTO audit(actor_id,subject_id,action,details,created_at,channel_id) VALUES(?,?,?,?,?,?)", (str(actor_id) if actor_id else None, str(subject_id) if subject_id else None, action, dump(details or {}), now(), str(self.bot.settings.log_channel_id or 0)))
        await self.flush_one(cur.lastrowid)
    async def flush_one(self, audit_id):
        row=await self.bot.db.fetchone("SELECT * FROM audit WHERE id=?",(audit_id,))
        if not row or row['sent']: return
        channel = None
        guild = self.bot.get_guild(self.bot.settings.guild_id) if self.bot.settings.guild_id else None
        if guild:
            from services.channel_config import get_channel
            channel = await get_channel(self.bot, guild, 'logs')
        if channel is None:
            channel=self.bot.get_channel(int(row['channel_id'] or 0))
        if channel is None and guild:
            channel = next((item for item in guild.text_channels if item.name == 'системные-логи'), None)
        if not channel: return
        from services.embed_builder import embed
        e=embed(f"Аудит: {row['action']}", f"Исполнитель: `{row['actor_id'] or 'система'}`\nОбъект: `{row['subject_id'] or '—'}`\nВремя: {row['created_at']}\nДанные: `{row['details'][:800]}`")
        try: await channel.send(embed=e); await self.bot.db.execute("UPDATE audit SET sent=1 WHERE id=?",(audit_id,))
        except Exception:
            logging.exception("Не удалось отправить запись аудита #%s", audit_id)
    async def flush_pending(self):
        for row in await self.bot.db.fetchall("SELECT id FROM audit WHERE sent=0 ORDER BY id LIMIT 50"): await self.flush_one(row['id'])
