import sqlite3
import discord
from discord import app_commands
from discord.ext import commands
from services.permissions import can_review
from utils.constants import now
from utils.validators import clean
from utils.helpers import dump
from services.channel_config import get_channel
class Reports(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='отчёт',description='Отправить недельный отчёт')
 async def report(self,i,игровой_ник:str,выполненные_задания:str,ссылки:str,просмотры:int,стримы:int=0,комментарий:str=''):
  if просмотры<0 or стримы<0: return await i.response.send_message('Числа не могут быть отрицательными.',ephemeral=True)
  member=await self.bot.db.fetchone('SELECT 1 FROM members WHERE user_id=? AND active=1',(str(i.user.id),))
  if not member: return await i.response.send_message('Отправлять недельные отчёты могут только действующие участники медиа.',ephemeral=True)
  try:
   week=self.bot.week_key(); payload={'tasks':clean(выполненные_задания,1500),'links':clean(ссылки,1500),'views':просмотры,'streams':стримы,'comment':комментарий[:1000]}
  except ValueError as exc: return await i.response.send_message(str(exc),ephemeral=True)
  try: await self.bot.db.execute('INSERT INTO reports(user_id,week_key,game_nick,payload,created_at) VALUES(?,?,?,?,?)',(str(i.user.id),week,clean(игровой_ник,64),dump(payload),now()))
  except sqlite3.IntegrityError: return await i.response.send_message('Отчёт за эту неделю уже отправлен.',ephemeral=True)
  await self.bot.audit.record('report_submitted',i.user.id,i.user.id,{'week':week})
  channel = await get_channel(self.bot, i.guild, 'reports') if i.guild else None
  if channel:
   from services.embed_builder import embed
   await channel.send(embed=embed(f'Новый отчёт • {игровой_ник[:64]}', f'Участник: {i.user.mention}\nНеделя: {week}\nЗадания: {payload["tasks"][:700]}\nСсылки: {payload["links"][:700]}\nПросмотры: {просмотры} • Стримы: {стримы}'))
  await i.response.send_message('Отчёт отправлен на проверку.' + (f' Канал проверки: {channel.mention}.' if channel else ''),ephemeral=True)
 @app_commands.command(name='отчёт_решение',description='Принять или отклонить отчёт')
 async def decide(self,i,идентификатор:int,принять:bool,причина:str=''):
  if not can_review(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  if not принять and not причина.strip(): return await i.response.send_message('Для отказа обязательна причина.',ephemeral=True)
  row=await self.bot.db.fetchone("SELECT * FROM reports WHERE id=? AND status='pending'",(идентификатор,))
  if not row: return await i.response.send_message('Отчёт не найден или уже рассмотрен.',ephemeral=True)
  cur=await self.bot.db.execute("UPDATE reports SET status=?,reviewer_id=?,reason=? WHERE id=? AND status='pending'",('accepted' if принять else 'rejected',str(i.user.id),причина,идентификатор))
  if cur.rowcount != 1: return await i.response.send_message('Отчёт уже был обработан.',ephemeral=True)
  if принять:
   import json
   p=json.loads(row['payload']); await self.bot.db.execute('INSERT INTO content_stats(user_id,kind,amount,source,created_at,reviewer_id) VALUES(?,?,?,?,?,?)',(row['user_id'],'views',p['views'],'report',now(),str(i.user.id))); await self.bot.db.execute('INSERT INTO content_stats(user_id,kind,amount,source,created_at,reviewer_id) VALUES(?,?,?,?,?,?)',(row['user_id'],'streams',p['streams'],'report',now(),str(i.user.id)))
   await self.bot.db.execute('UPDATE members SET views=views+?, streams=streams+? WHERE user_id=?',(p['views'],p['streams'],row['user_id']))
  await self.bot.audit.record('report_decision',i.user.id,row['user_id'],{'id':идентификатор,'accepted':принять,'reason':причина}); await i.response.send_message('Решение сохранено.',ephemeral=True)
async def setup(bot): await bot.add_cog(Reports(bot))
