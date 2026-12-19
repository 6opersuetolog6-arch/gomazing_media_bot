import discord
class NotificationService:
    def __init__(self, bot): self.bot=bot
    async def user(self, user_id, message):
        try:
            user=self.bot.get_user(int(user_id)) or await self.bot.fetch_user(int(user_id)); await user.send(message); return True
        except (discord.HTTPException, discord.NotFound, ValueError): return False

