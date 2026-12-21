import discord
from discord import app_commands
from discord.ext import commands
from utils import premium_embed, staff_allowed

class Reprimands(commands.Cog):
    def __init__(self, bot): self.bot = bot

    def staff_check(self, interaction):
        return isinstance(interaction.user, discord.Member) and staff_allowed(interaction.user, self.bot.cfg.reprimand_roles)

    @app_commands.command(name="выговор", description="Выдать участнику Media Team выговор")
    @app_commands.describe(пользователь="Участник медиа-состава", причина="Причина", медиа="Площадка или направление")
    async def reprimand(self, interaction: discord.Interaction, пользователь: discord.Member, причина: str, медиа: str):
        if not self.staff_check(interaction):
            await interaction.response.send_message("Недостаточно прав.", ephemeral=True); return
        if not any(r.id in self.bot.cfg.media_roles for r in пользователь.roles):
            await interaction.response.send_message("Пользователь не состоит в Media Team.", ephemeral=True); return
        await interaction.response.defer(ephemeral=True, thinking=True)
        created, count = await self.bot.db.add_reprimand(пользователь.id, interaction.user.id, причина, медиа, maximum=3)
        if not created:
            await interaction.followup.send("У пользователя уже максимальные 3 активных выговора.", ephemeral=True)
            return
        e = premium_embed("Выдан выговор Media Team", f"**Участник:** {пользователь.mention}\n**Причина:** {причина}\n**Медиа:** {медиа}\n**Выдал:** {interaction.user.mention}\n**Активные выговоры:** {count}/3\n**Дата:** {discord.utils.format_dt(discord.utils.utcnow(), 'F')}", color=discord.Color.orange())
        channel = self.bot.get_channel(self.bot.cfg.reprimands_channel_id)
        if channel:
            try:
                await channel.send(embed=e)
            except discord.HTTPException:
                import logging
                logging.getLogger("media_team").exception("Не удалось отправить уведомление о выговоре")
        if count == 3:
            for rid in self.bot.cfg.management_roles:
                role = interaction.guild.get_role(rid)
                if role:
                    for member in role.members:
                        try: await member.send(f"У {пользователь.mention} достигнут лимит: 3 активных выговора.")
                        except discord.HTTPException: pass
        await interaction.followup.send(f"Выговор выдан. Активных: {count}/3.", ephemeral=True)

    @app_commands.command(name="снять_выговор", description="Снять один активный выговор")
    @app_commands.describe(пользователь="Участник", причина_снятия="Причина снятия")
    async def remove_reprimand(self, interaction: discord.Interaction, пользователь: discord.Member, причина_снятия: str):
        if not self.staff_check(interaction):
            await interaction.response.send_message("Недостаточно прав.", ephemeral=True); return
        await interaction.response.defer(ephemeral=True, thinking=True)
        record_id, count = await self.bot.db.remove_reprimand(пользователь.id, interaction.user.id, причина_снятия)
        if record_id is None:
            await interaction.followup.send("У пользователя нет активных выговоров.", ephemeral=True); return
        e = premium_embed("Выговор снят", f"**Участник:** {пользователь.mention}\n**Причина снятия:** {причина_снятия}\n**Снял:** {interaction.user.mention}\n**Осталось активных:** {count}/3\n**Дата:** {discord.utils.format_dt(discord.utils.utcnow(), 'F')}", color=discord.Color.green())
        channel = self.bot.get_channel(self.bot.cfg.reprimands_channel_id)
        if channel:
            try:
                await channel.send(embed=e)
            except discord.HTTPException:
                import logging
                logging.getLogger("media_team").exception("Не удалось отправить уведомление о снятии выговора")
        await interaction.followup.send(f"Один выговор снят. Осталось: {count}/3.", ephemeral=True)

async def setup(bot): await bot.add_cog(Reprimands(bot))
