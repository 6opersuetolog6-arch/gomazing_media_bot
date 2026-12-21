import asyncio
import logging
from pathlib import Path
import discord
from discord.ext import commands
from config import load_config
from database import Database
from services.application_service import ApplicationService
from services.synchronization_service import SynchronizationService
from views.common import ReviewView


class MediaTeamBot(commands.Bot):
    def __init__(self, cfg):
        intents = discord.Intents.default()
        intents.guilds = True
        intents.members = True
        super().__init__(command_prefix="!", intents=intents)
        self.cfg = cfg
        self.db = Database(cfg.database_path)
        self.app_service = ApplicationService(self)
        self.sync_service = SynchronizationService(self)

    def make_review_view(self, app_id, kind):
        return ReviewView(self, app_id, kind)

    async def setup_hook(self):
        await self.db.connect()
        await self.db.recover_processing_applications()
        for extension in ("cogs.panels", "cogs.weekly_tasks", "cogs.reprimands", "cogs.synchronization", "cogs.permission_audit"):
            await self.load_extension(extension)
        from views.common import PublicPanelView
        for panel in ("media", "promo", "assistance", "salary"):
            self.add_view(PublicPanelView(self, panel))
        for row in await self.db.pending_applications():
            self.add_view(ReviewView(self, row["id"], row["kind"]))
        guild = discord.Object(id=self.cfg.main_guild_id)
        self.tree.copy_global_to(guild=guild)
        await self.tree.sync(guild=guild)
        logging.getLogger("media_team").info("Slash-команды синхронизированы с основным сервером")

    async def close(self):
        try:
            await super().close()
        finally:
            await self.db.close()


async def main():
    cfg = load_config()
    Path(cfg.log_path).parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        handlers=[logging.FileHandler(cfg.log_path, encoding="utf-8"), logging.StreamHandler()],
    )
    log = logging.getLogger("media_team")
    bot = MediaTeamBot(cfg)
    try:
        async with bot:
            await bot.start(cfg.token)
    except KeyboardInterrupt:
        log.info("Остановка по Ctrl+C")


if __name__ == "__main__":
    asyncio.run(main())
