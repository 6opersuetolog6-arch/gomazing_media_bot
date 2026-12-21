from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
import discord
from discord.ext import commands
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from utils import premium_embed


class WeeklyTasks(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.scheduler = AsyncIOScheduler(timezone=ZoneInfo(bot.cfg.timezone))
        self._started = False

    async def publish(self):
        now = datetime.now(ZoneInfo(self.bot.cfg.timezone))
        iso_week = now.strftime("%G-W%V")
        if await self.bot.db.get_setting("weekly_tasks_week") == iso_week:
            return
        channel = self.bot.get_channel(self.bot.cfg.weekly_tasks_channel_id)
        if channel is None:
            channel = await self.bot.fetch_channel(self.bot.cfg.weekly_tasks_channel_id)
        if not isinstance(channel, discord.TextChannel):
            raise RuntimeError("Канал еженедельных заданий недоступен или имеет неверный тип")
        weekday = {"mon": 0, "tue": 1, "wed": 2, "thu": 3, "fri": 4, "sat": 5, "sun": 6}[self.bot.cfg.weekly_tasks_day]
        days_since = (now.weekday() - weekday) % 7
        scheduled_date = now.date() - timedelta(days=days_since)
        scheduled_at = datetime.combine(scheduled_date, datetime.min.time(), tzinfo=now.tzinfo).replace(
            hour=self.bot.cfg.weekly_tasks_hour, minute=self.bot.cfg.weekly_tasks_minute
        )
        if now < scheduled_at:
            return
        start = scheduled_date
        end = start + timedelta(days=6)
        embed = premium_embed("Еженедельные задания Media Team", f"**Период выполнения:** {start:%d.%m.%Y} – {end:%d.%m.%Y}")
        embed.add_field(name="TWITCH", value="Провести **4 стрима**.", inline=True)
        embed.add_field(name="YOUTUBE", value="Снять **2 видео**.", inline=True)
        embed.add_field(name="TIKTOK", value="Снять **10 видео**.", inline=True)
        embed.add_field(name="Напоминание", value="Выполните задания в течение указанного периода. При возникновении проблем заранее сообщите руководству.", inline=False)
        await channel.send(embed=embed)
        await self.bot.db.set_setting("weekly_tasks_week", iso_week)

    @commands.Cog.listener()
    async def on_ready(self):
        if self._started:
            return
        self._started = True
        self.scheduler.add_job(
            self.publish,
            CronTrigger(day_of_week=self.bot.cfg.weekly_tasks_day, hour=self.bot.cfg.weekly_tasks_hour,
                        minute=self.bot.cfg.weekly_tasks_minute, timezone=ZoneInfo(self.bot.cfg.timezone)),
            id="weekly_tasks", replace_existing=True,
        )
        self.scheduler.start()
        await self.publish()

    def cog_unload(self):
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)


async def setup(bot):
    await bot.add_cog(WeeklyTasks(bot))
