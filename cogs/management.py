import discord
from discord.ext import commands
from discord import app_commands
from services.permissions import require_admin
from services.embed_builder import embed
from utils.constants import CHAPTERS,now
class Management(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='панель',description='Открыть панель руководства')
 async def panel(self,i):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  e=embed('Панель руководства','Доступные разделы: заявки, задания, выплаты, наказания, продвижение, чёрный список, статистика, рейтинг и архив. Для действий используйте соответствующие slash-команды.');
  await i.response.send_message(embed=e,ephemeral=True)
 @app_commands.command(name='регламент_изменить',description='Создать или изменить главу регламента')
 async def regulation(self,i,глава:int,заголовок:str,текст:str):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  if not 1<=глава<=10: return await i.response.send_message('Номер главы: от 1 до 10.',ephemeral=True)
  await self.bot.db.execute('INSERT INTO regulations(chapter,title,body,updated_at) VALUES(?,?,?,?) ON CONFLICT(chapter) DO UPDATE SET title=excluded.title,body=excluded.body,updated_at=excluded.updated_at',(глава,заголовок[:100],текст[:3500],now())); await self.bot.audit.record('regulation_updated',i.user.id,details={'chapter':глава}); await i.response.send_message('Глава сохранена.',ephemeral=True)
 @app_commands.command(name='регламент',description='Показать главу регламента')
 async def show_regulation(self,i,глава:int):
  r=await self.bot.db.fetchone('SELECT * FROM regulations WHERE chapter=?',(глава,))
  if not r: return await i.response.send_message(f'Глава {глава}: {CHAPTERS[глава-1] if 1<=глава<=10 else "неизвестна"}. Текст ещё не добавлен.',ephemeral=True)
  await i.response.send_message(embed=embed(r['title'],r['body']),ephemeral=True)
 @app_commands.command(name='помощь_запрос',description='Зарегистрировать запрос помощи')
 async def help_request(self,i,игровой_ник:str,что_нужно:str,комментарий:str=''):
  import json
  await self.bot.db.execute('INSERT INTO help_requests(user_id,payload,created_at) VALUES(?,?,?)',(str(i.user.id),json.dumps({'nick':игровой_ник[:64],'need':что_нужно[:500],'comment':комментарий[:1000]},ensure_ascii=False),now())); await i.response.send_message('Запрос зарегистрирован.',ephemeral=True)
 @app_commands.command(name='помощь_решение',description='Рассмотреть запрос помощи')
 async def help_decide(self,i,номер:int,одобрить:bool,причина:str=''):
  try: require_admin(i.user)
  except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
  cur=await self.bot.db.execute("UPDATE help_requests SET status=?,reviewer_id=?,reason=? WHERE id=? AND status='pending'",('approved' if одобрить else 'rejected',str(i.user.id),причина,номер))
  if cur.rowcount!=1: return await i.response.send_message('Запрос не найден или закрыт.',ephemeral=True)
  await self.bot.audit.record('help_request_decision',i.user.id,details={'id':номер,'approved':одобрить,'reason':причина}); await i.response.send_message('Решение сохранено.',ephemeral=True)
async def setup(bot): await bot.add_cog(Management(bot))
