from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from utils.constants import now
class TaskScheduler:
    def __init__(self, bot): self.bot=bot; self.scheduler=AsyncIOScheduler(timezone=bot.settings.timezone)
    def start(self):
        self.scheduler.add_job(self.weekly_issue, CronTrigger(day_of_week='mon', hour=9, minute=0), id='weekly_tasks', replace_existing=True)
        self.scheduler.add_job(self.bot.audit.flush_pending, 'interval', minutes=2, id='audit_flush', replace_existing=True)
        self.scheduler.add_job(self.backup, 'interval', hours=24, id='db_backup', replace_existing=True)
        self.scheduler.start()
    async def weekly_issue(self):
        week=self.bot.week_key()
        members=await self.bot.db.fetchall("SELECT * FROM members WHERE active=1")
        for m in members:
            tasks=await self.bot.db.fetchall("SELECT * FROM tasks WHERE active=1 AND level=? AND platform IN (?, 'Все')",(m['level'],m['platform']))
            for t in tasks:
                await self.bot.db.execute("INSERT OR IGNORE INTO issued_tasks(task_id,user_id,title_snapshot,description_snapshot,week_key,issued_at) VALUES(?,?,?,?,?,?)",(t['id'],m['user_id'],t['title'],t['description'],week,now()))
        await self.bot.audit.record('weekly_tasks_issued', details={'week':week,'members':len(members)})
    async def backup(self):
        from pathlib import Path
        from datetime import datetime, timezone
        path=Path(self.bot.settings.backup_dir)/f"gomazing-{datetime.now(timezone.utc):%Y%m%d-%H%M%S}.sqlite3"
        await self.bot.db.backup(path)
    def stop(self):
        if self.scheduler.running: self.scheduler.shutdown(wait=False)

