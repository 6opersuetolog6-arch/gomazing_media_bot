from discord.ext import commands
from discord import app_commands
from services.permissions import can_manage
from utils.constants import now
class Blacklist(commands.Cog):
 def __init__(self,bot): self.bot=bot
 ch=app_commands.Group(name='чс',description='Чёрный список')
 @ch.command(name='добавить',description='Добавить в чёрный список')
 async def add(self,i,пользователь_id:str,игровой_ник:str,причина:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  await self.bot.db.execute('INSERT INTO blacklist(user_id,game_nick,reason,actor_id,created_at) VALUES(?,?,?,?,?) ON CONFLICT(user_id) DO UPDATE SET game_nick=excluded.game_nick,reason=excluded.reason,actor_id=excluded.actor_id,created_at=excluded.created_at',(пользователь_id,игровой_ник[:64],причина[:500],str(i.user.id),now())); await self.bot.audit.record('blacklist_added',i.user.id,пользователь_id,{'reason':причина}); await i.response.send_message('Добавлено в чёрный список.',ephemeral=True)
 @ch.command(name='удалить',description='Удалить из чёрного списка')
 async def remove(self,i,пользователь_id:str,причина:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  cur=await self.bot.db.execute('DELETE FROM blacklist WHERE user_id=?',(пользователь_id,)); await self.bot.audit.record('blacklist_removed',i.user.id,пользователь_id,{'reason':причина}); await i.response.send_message('Запись удалена.' if cur.rowcount else 'Запись не найдена.',ephemeral=True)
 @ch.command(name='проверить',description='Проверить пользователя')
 async def check(self,i,пользователь_id:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  r=await self.bot.db.fetchone('SELECT * FROM blacklist WHERE user_id=?',(пользователь_id,)); await i.response.send_message(f"В ЧС: {r['game_nick']} • {r['reason']}" if r else 'Пользователя нет в ЧС.',ephemeral=True)
async def setup(bot): await bot.add_cog(Blacklist(bot))
