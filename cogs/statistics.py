from discord.ext import commands
from discord import app_commands
from services.permissions import can_manage
from utils.constants import now
class Statistics(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='статистика_внести',description='Внести проверенную статистику участника')
 async def add(self,i,пользователь_id:str,тип:str,количество:int,источник:str):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  if тип not in ('videos','views','streams') or количество<0: return await i.response.send_message('Допустимые типы: videos, views, streams; число неотрицательное.',ephemeral=True)
  await self.bot.db.execute('INSERT INTO content_stats(user_id,kind,amount,source,created_at,reviewer_id) VALUES(?,?,?,?,?,?)',(пользователь_id,тип,количество,источник[:200],now(),str(i.user.id)))
  col={'videos':'videos','views':'views','streams':'streams'}[тип]; await self.bot.db.execute(f'UPDATE members SET {col}={col}+? WHERE user_id=?',(количество,пользователь_id)); await self.bot.audit.record('stats_added',i.user.id,пользователь_id,{'type':тип,'amount':количество}); await i.response.send_message('Статистика внесена.',ephemeral=True)
async def setup(bot): await bot.add_cog(Statistics(bot))
