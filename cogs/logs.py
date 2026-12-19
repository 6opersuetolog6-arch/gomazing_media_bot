from discord.ext import commands
from discord import app_commands
from services.permissions import is_developer
class Logs(commands.Cog):
 def __init__(self,bot): self.bot=bot
 @app_commands.command(name='логи_повторить',description='Повторить отправку не доставленных логов')
 async def retry(self,i):
  if not is_developer(i.user): return await i.response.send_message('Только разработчик.',ephemeral=True)
  await self.bot.audit.flush_pending(); pending=await self.bot.db.fetchone('SELECT COUNT(*) n FROM audit WHERE sent=0'); await i.response.send_message(f"Осталось в очереди: {pending['n']}",ephemeral=True)
async def setup(bot): await bot.add_cog(Logs(bot))
