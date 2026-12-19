import discord
from discord.ext import commands
from discord import app_commands
from services.permissions import can_manage
from services.embed_builder import embed
class Ranking(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='рейтинг',description='Показать рейтинг медиа')
 async def ranking(self,i,платформа:str='Все'):
  if платформа not in ('Все','TikTok','YouTube','Twitch'): return await i.response.send_message('Неизвестная платформа.',ephemeral=True)
  sql='SELECT game_nick,platform,level,videos,views,streams,quality FROM members WHERE active=1'; params=()
  if платформа!='Все': sql+=' AND platform=?'; params=(платформа,)
  rows=await self.bot.db.fetchall(sql+' ORDER BY (videos+streams*3+views/1000.0+quality*5) DESC LIMIT 15',params)
  desc='\n'.join(f"**{n}. {r['game_nick']}** • L{r['level']} • {r['platform']} • {r['videos']} видео • {r['views']} просмотров • {r['streams']} стримов" for n,r in enumerate(rows,1)) or 'Пока нет данных.'
  await i.response.send_message(embed=embed(f'Рейтинг медиа • {платформа}',desc),ephemeral=True)
async def setup(bot): await bot.add_cog(Ranking(bot))
