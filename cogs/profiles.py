import discord
from discord import app_commands
from discord.ext import commands
from services.permissions import is_admin
from services.embed_builder import embed
class Profiles(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='профиль',description='Посмотреть профиль медиа')
 async def profile(self,i,пользователь:discord.Member=None):
  target=пользователь or i.user
  if target.id!=i.user.id and not is_admin(i.user): return await i.response.send_message('Можно просматривать только собственный профиль.',ephemeral=True)
  m=await self.bot.db.fetchone('SELECT * FROM members WHERE user_id=?',(str(target.id),))
  if not m: return await i.response.send_message('Профиль не найден.',ephemeral=True)
  warns=await self.bot.db.fetchone('SELECT COUNT(*) n FROM warnings WHERE user_id=? AND removed_at IS NULL',(str(target.id),)); promo=m['promo_code'] or 'Не зарегистрирован'
  e=embed(f"Профиль • {m['game_nick']}"); e.add_field(name='Участник',value=target.mention); e.add_field(name='Уровень',value=str(m['level'])); e.add_field(name='Платформа',value=m['platform']); e.add_field(name='Дата вступления',value=m['joined_at'][:10]); e.add_field(name='Промокод',value=promo); e.add_field(name='Видео / просмотры / стримы',value=f"{m['videos']} / {m['views']} / {m['streams']}"); e.add_field(name='Выговоры',value=str(warns['n'])); await i.response.send_message(embed=e,ephemeral=True)
 @app_commands.command(name='статистика',description='Статистика медиа')
 async def stats(self,i,пользователь:discord.Member=None):
  target=пользователь or i.user
  if target.id!=i.user.id and not is_admin(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  rows=await self.bot.db.fetchall('SELECT kind,SUM(amount) total FROM content_stats WHERE user_id=? GROUP BY kind',(str(target.id),)); values={r['kind']:r['total'] for r in rows}
  await i.response.send_message(f"Статистика {target.mention}: видео {values.get('videos',0)}, просмотры {values.get('views',0)}, стримы {values.get('streams',0)}.",ephemeral=True)
async def setup(bot): await bot.add_cog(Profiles(bot))
