from discord.ext import commands
from discord import app_commands
from discord.ext import commands
from services.permissions import can_manage
from utils.constants import now
class Warnings(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='выговор',description='Выдать выговор участнику')
 async def add(self,i,пользователь:discord.Member,причина:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  await self.bot.db.execute('INSERT INTO warnings(user_id,reason,issuer_id,created_at) VALUES(?,?,?,?)',(str(пользователь.id),причина[:500],str(i.user.id),now()))
  row=await self.bot.db.fetchone('SELECT COUNT(*) n FROM warnings WHERE user_id=? AND removed_at IS NULL',(str(пользователь.id),)); count=row['n']
  await self.bot.audit.record('warning_issued',i.user.id,пользователь.id,{'reason':причина,'active_count':count})
  if count>=3: await self.bot.audit.record('three_warnings_review_required',i.user.id,пользователь.id,{'count':count})
  await i.response.send_message(f'Выговор выдан. Активных выговоров: {count}. При трёх требуется рассмотрение руководства; автоматического исключения нет.',ephemeral=True)
 @app_commands.command(name='снятьвыговор',description='Снять активный выговор')
 async def remove(self,i,идентификатор:int,причина:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  cur=await self.bot.db.execute('UPDATE warnings SET removed_at=?,remover_id=?,removal_reason=? WHERE id=? AND removed_at IS NULL',(now(),str(i.user.id),причина[:500],идентификатор))
  if cur.rowcount!=1: return await i.response.send_message('Активный выговор не найден.',ephemeral=True)
  await self.bot.audit.record('warning_removed',i.user.id,details={'id':идентификатор,'reason':причина}); await i.response.send_message('Выговор снят.',ephemeral=True)
async def setup(bot): await bot.add_cog(Warnings(bot))
