import discord

class RejectionModal(discord.ui.Modal):
    def __init__(self, bot, app_id, kind):
        super().__init__(title="Причина отказа", custom_id=f"mt:rejectmodal:{app_id}")
        self.bot, self.app_id, self.kind = bot, app_id, kind
        self.reason = discord.ui.TextInput(label="Причина отказа", style=discord.TextStyle.paragraph, min_length=3, max_length=800, required=True)
        self.add_item(self.reason)

    async def on_submit(self, interaction):
        await self.bot.app_service.review(interaction, self.app_id, "rejected", str(self.reason.value).strip())
