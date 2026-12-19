import discord
from discord import app_commands
from discord.ext import commands
from services.permissions import can_manage
from utils.constants import LEVEL_ROLES,now
class Promotions(commands.Cog):
 def __init__(self,bot): self.bot=bot
 async def change(self,i,user,level,reason,down=False):
  if not can_manage(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  if level not in (1,2,3): return await i.response.send_message('Уровень должен быть 1, 2 или 3.',ephemeral=True)
  old=await self.bot.db.fetchone('SELECT level FROM members WHERE user_id=?',(str(user.id),))
  if not old: return await i.response.send_message('Профиль участника не найден.',ephemeral=True)
  if old['level']==level: return await i.response.send_message('У участника уже этот уровень.',ephemeral=True)
  old_id=getattr(self.bot.settings,LEVEL_ROLES[old['level']]); new_id=getattr(self.bot.settings,LEVEL_ROLES[level]); old_role=i.guild.get_role(old_id); new_role=i.guild.get_role(new_id)
  if not new_role:
   return await i.response.send_message('Роль нового уровня не настроена. Проверьте ROLE_MEDIA_1_ID / ROLE_MEDIA_2_ID / ROLE_MEDIA_3_ID в .env.',ephemeral=True)
  if not old_role:
   return await i.response.send_message('Роль текущего уровня не найдена на сервере. База не изменена.',ephemeral=True)
  try:
   if old_role: await user.remove_roles(old_role,reason=reason)
   await user.add_roles(new_role,reason=reason)
  except discord.HTTPException: return await i.response.send_message('Discord не позволил изменить роли. База не обновлена.',ephemeral=True)
  await self.bot.db.execute('UPDATE members SET level=? WHERE user_id=?',(level,str(user.id))); await self.bot.db.execute('INSERT INTO promotions(user_id,old_level,new_level,reason,actor_id,created_at) VALUES(?,?,?,?,?,?)',(str(user.id),old['level'],level,reason,str(i.user.id),now()))
  await self.bot.audit.record('member_demotion' if down else 'member_promotion',i.user.id,user.id,{'from':old['level'],'to':level,'reason':reason}); await i.response.send_message('Уровень изменён.',ephemeral=True)
 @app_commands.command(name='повысить',description='Изменить уровень участника')
 async def promote(self,i,пользователь:discord.Member,уровень:int,причина:str): await self.change(i,пользователь,уровень,причина)
 @app_commands.command(name='понизить',description='Изменить уровень участника')
 async def demote(self,i,пользователь:discord.Member,уровень:int,причина:str): await self.change(i,пользователь,уровень,причина,True)
async def setup(bot): await bot.add_cog(Promotions(bot))
