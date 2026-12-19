import sqlite3
import discord
from discord import app_commands
from discord.ext import commands
from services.permissions import require_admin
from utils.constants import now
from services.channel_config import get_channel
class Tasks(commands.Cog):
 def __init__(self,bot): self.bot=bot
 task=app_commands.Group(name='задание',description='Управление заданиями')
 @task.command(name='создать',description='Создать шаблон задания')
 async def create(self,i,title:str,описание:str,уровень:int,платформа:str):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  if уровень not in (1,2,3) or платформа not in ('TikTok','YouTube','Twitch','Все'): return await i.response.send_message('Проверьте уровень и платформу.',ephemeral=True)
  await self.bot.db.execute('INSERT INTO tasks(title,description,level,platform,created_at) VALUES(?,?,?,?,?)',(title[:100],описание[:1500],уровень,платформа,now()))
  channel = await get_channel(self.bot, i.guild, 'tasks') if i.guild else None
  if channel:
   from services.embed_builder import embed
   await channel.send(embed=embed(f'Новое задание • уровень {уровень}', f'**{title[:100]}**\n{описание[:1400]}\nПлатформа: {платформа}'))
  await i.response.send_message('Задание добавлено.' + (f' Опубликовано в {channel.mention}.' if channel else ''),ephemeral=True)
 @task.command(name='список',description='Показать активные задания')
 async def listing(self,i):
  rows=await self.bot.db.fetchall('SELECT * FROM tasks WHERE active=1 ORDER BY level,id'); text='\n'.join(f"#{r['id']} • L{r['level']} • {r['platform']}: {r['title']}" for r in rows) or 'Заданий пока нет.'
  await i.response.send_message(text[:1900],ephemeral=True)
 @task.command(name='удалить',description='Архивировать шаблон задания')
 async def delete(self,i,идентификатор:int):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  await self.bot.db.execute('UPDATE tasks SET active=0 WHERE id=?',(идентификатор,)); await i.response.send_message('Задание деактивировано. Уже выданные копии не изменены.',ephemeral=True)
 @task.command(name='выдать',description='Выдать задание участнику')
 async def issue(self,i,участник:discord.Member,задание:int):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  t=await self.bot.db.fetchone('SELECT * FROM tasks WHERE id=? AND active=1',(задание,));
  if not t: return await i.response.send_message('Активное задание не найдено.',ephemeral=True)
  try: await self.bot.db.execute('INSERT INTO issued_tasks(task_id,user_id,title_snapshot,description_snapshot,week_key,issued_at) VALUES(?,?,?,?,?,?)',(t['id'],str(участник.id),t['title'],t['description'],self.bot.week_key(),now()))
  except sqlite3.IntegrityError: return await i.response.send_message('Это задание уже выдано участнику на текущую неделю.',ephemeral=True)
  await self.bot.audit.record('task_issued',i.user.id,участник.id,{'task':задание}); await i.response.send_message('Задание выдано.',ephemeral=True)
async def setup(bot): await bot.add_cog(Tasks(bot))
