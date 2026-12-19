import sqlite3
import discord
from discord import app_commands
from discord.ext import commands
from services.permissions import can_review
from utils.constants import now
from utils.helpers import dump
from utils.validators import clean
from services.channel_config import get_channel
class Salary(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='зп_заявка',description='Подать заявку на недельную награду')
 async def request(self,i,игровой_ник:str,доказательства:str,комментарий:str=''):
  member=await self.bot.db.fetchone('SELECT level FROM members WHERE user_id=? AND active=1',(str(i.user.id),))
  if not member: return await i.response.send_message('Профиль медиа не найден.',ephemeral=True)
  try:
   game_nick=clean(игровой_ник,64); proof=clean(доказательства,1500)
  except ValueError as exc: return await i.response.send_message(str(exc),ephemeral=True)
  try: await self.bot.db.execute('INSERT INTO salary_requests(user_id,week_key,game_nick,payload,created_at) VALUES(?,?,?,?,?)',(str(i.user.id),self.bot.week_key(),game_nick,dump({'proof':proof,'comment':комментарий[:1000],'level':member['level']}),now()))
  except sqlite3.IntegrityError: return await i.response.send_message('Заявка на награду за эту неделю уже подана.',ephemeral=True)
  channel = await get_channel(self.bot, i.guild, 'salary') if i.guild else None
  if channel:
   from services.embed_builder import embed
   await channel.send(embed=embed('Заявка на выплату', f'Участник: {i.user.mention}\nНик: {игровой_ник[:64]}\nУровень: {member["level"]}\nДоказательства: {доказательства[:900]}\nКомментарий: {комментарий[:500] or "—"}'))
  await i.response.send_message('Заявка зарегистрирована. Одобрение не означает, что награда уже выдана.' + (f' Канал: {channel.mention}.' if channel else ''),ephemeral=True)
 @app_commands.command(name='зп_решение',description='Одобрить или отклонить заявку на награду')
 async def decision(self,i,номер:int,одобрить:bool,награда:str='',причина:str=''):
  if not can_review(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  if not одобрить and not причина.strip(): return await i.response.send_message('Для отказа укажите причину.',ephemeral=True)
  row=await self.bot.db.fetchone("SELECT * FROM salary_requests WHERE id=? AND status='pending'",(номер,))
  if not row: return await i.response.send_message('Заявка не найдена или уже обработана.',ephemeral=True)
  await self.bot.db.execute("UPDATE salary_requests SET status=?,reward=?,reviewer_id=? WHERE id=? AND status='pending'",('approved' if одобрить else 'rejected',награда[:300] or причина,str(i.user.id),номер))
  await self.bot.audit.record('salary_decision',i.user.id,row['user_id'],{'id':номер,'approved':одобрить,'reward':награда,'reason':причина}); await i.response.send_message('Решение сохранено. Фактическую выдачу отметьте отдельной командой.',ephemeral=True)
 @app_commands.command(name='зп_выдана',description='Подтвердить фактическую выдачу награды')
 async def fulfilled(self,i,номер:int):
  if not can_review(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  cur=await self.bot.db.execute("UPDATE salary_requests SET fulfilled_at=?,fulfiller_id=? WHERE id=? AND status='approved' AND fulfilled_at IS NULL",(now(),str(i.user.id),номер))
  if cur.rowcount!=1: return await i.response.send_message('Нет одобренной невыданной заявки с таким номером.',ephemeral=True)
  await self.bot.audit.record('salary_fulfilled',i.user.id,details={'id':номер}); await i.response.send_message('Фактическая выдача отмечена.',ephemeral=True)
async def setup(bot): await bot.add_cog(Salary(bot))
