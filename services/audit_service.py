from utils.constants import now
from utils.helpers import dump
class AuditService:
    def __init__(self, bot): self.bot=bot
    async def record(self, action, actor_id=None, subject_id=None, details=None):
        db=self.bot.db
        await db.execute("INSERT INTO audit(actor_id,subject_id,action,details,created_at,channel_id) VALUES(?,?,?,?,?,?)", (str(actor_id) if actor_id else None, str(subject_id) if subject_id else None, action, dump(details or {}), now(), str(self.bot.settings.log_channel_id or 0)))
        row=await db.fetchone("SELECT last_insert_rowid() AS id")
        await self.flush_one(row['id'])
    async def flush_one(self, audit_id):
        row=await self.bot.db.fetchone("SELECT * FROM audit WHERE id=?",(audit_id,))
        if not row or row['sent']: return
        channel=self.bot.get_channel(int(row['channel_id'] or 0))
        if not channel: return
        from services.embed_builder import embed
        e=embed(f"Аудит: {row['action']}", f"Исполнитель: `{row['actor_id'] or 'система'}`\nОбъект: `{row['subject_id'] or '—'}`\nВремя: {row['created_at']}\\nДанные: `{row['details'][:800]}`")
        try: await channel.send(embed=e); await self.bot.db.execute("UPDATE audit SET sent=1 WHERE id=?",(audit_id,))
        except Exception: pass
    async def flush_pending(self):
        for row in await self.bot.db.fetchall("SELECT id FROM audit WHERE sent=0 ORDER BY id LIMIT 50"): await self.flush_one(row['id'])

