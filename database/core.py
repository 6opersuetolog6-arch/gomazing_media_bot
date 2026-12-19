from dataclasses import dataclass
import aiosqlite
from pathlib import Path
from config import settings
from .migrations import migrate

@dataclass(frozen=True)
class ExecuteResult:
    rowcount: int
    lastrowid: int | None


class Database:
    def __init__(self, path=None): self.path = path or settings.database_path; self.conn = None
    async def connect(self):
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("PRAGMA journal_mode=WAL")
        await self.conn.execute("PRAGMA busy_timeout=5000")
        await migrate(self.conn)
        return self
    async def close(self):
        if self.conn: await self.conn.close(); self.conn = None
    async def execute(self, sql, params=()):
        async with self.conn.execute(sql, params) as cur:
            result = ExecuteResult(cur.rowcount, cur.lastrowid)
        await self.conn.commit()
        return result
    async def fetchone(self, sql, params=()):
        async with self.conn.execute(sql, params) as cur: return await cur.fetchone()
    async def fetchall(self, sql, params=()):
        async with self.conn.execute(sql, params) as cur: return await cur.fetchall()
    async def next_number(self, name):
        await self.conn.execute("BEGIN IMMEDIATE")
        try:
            await self.conn.execute("INSERT INTO counters(name,value) VALUES(?,1) ON CONFLICT(name) DO UPDATE SET value=value+1", (name,))
            cur = await self.conn.execute("SELECT value FROM counters WHERE name=?", (name,)); row = await cur.fetchone()
            await self.conn.commit(); return row[0]
        except Exception: await self.conn.rollback(); raise
    async def backup(self, destination):
        Path(destination).parent.mkdir(parents=True, exist_ok=True)
        async with aiosqlite.connect(destination) as target: await self.conn.backup(target)
