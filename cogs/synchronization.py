import discord
from discord.ext import commands

class Synchronization(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._initial_sync_done = False

    @commands.Cog.listener()
    async def on_ready(self):
        if self._initial_sync_done:
            return
        self._initial_sync_done = True
        await self.bot.sync_service.full_sync()

    @commands.Cog.listener()
    async def on_member_join(self, member):
        if member.guild.id in {self.bot.cfg.main_guild_id, self.bot.cfg.second_guild_id}:
            await self.bot.sync_service.reconcile_user(member.id)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        if member.guild.id == self.bot.cfg.main_guild_id:
            await self.bot.sync_service.reconcile_user(member.id)

    @commands.Cog.listener()
    async def on_member_update(self, before, after):
        if after.guild.id == self.bot.cfg.main_guild_id:
            before_ids = {r.id for r in before.roles} & self.bot.cfg.media_roles
            after_ids = {r.id for r in after.roles} & self.bot.cfg.media_roles
            if before_ids != after_ids:
                await self.bot.sync_service.reconcile_user(after.id)

async def setup(bot): await bot.add_cog(Synchronization(bot))
