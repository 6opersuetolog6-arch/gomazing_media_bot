from discord.ext import commands
from discord import app_commands
from services.permissions import can_assist
class Archive(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='архив_поиск',description='Поиск заявок в архиве по номеру или Discord ID')
 async def search(self,i,запрос:str):
  if not can_assist(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
  if запрос.isdigit(): rows=await self.bot.db.fetchall('SELECT * FROM applications WHERE number=? OR user_id=? ORDER BY id DESC LIMIT 10',(int(запрос),запрос))
  else: rows=await self.bot.db.fetchall('SELECT * FROM applications WHERE game_nick LIKE ? ORDER BY id DESC LIMIT 10',(f'%{запрос[:64]}%',))
  out='\n'.join(f"№{r['number']:04d} • {r['kind']} • {r['game_nick']} • {r['status']} • {r['created_at']}" for r in rows) or 'Ничего не найдено.'
  await i.response.send_message(out[:1900],ephemeral=True)
async def setup(bot): await bot.add_cog(Archive(bot))
