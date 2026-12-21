import asyncio
from datetime import datetime, timezone
from pathlib import Path
import aiosqlite

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS counters (kind TEXT PRIMARY KEY, value INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS applications (
 id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, number INTEGER NOT NULL,
 guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL, channel_id INTEGER,
 payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending',
 submitted_at TEXT NOT NULL, reviewed_at TEXT, reviewer_id INTEGER, reason TEXT,
 UNIQUE(kind, number));
CREATE INDEX IF NOT EXISTS idx_apps_status ON applications(status);
CREATE TABLE IF NOT EXISTS actions (
 id INTEGER PRIMARY KEY AUTOINCREMENT, application_id INTEGER,
 action TEXT NOT NULL, actor_id INTEGER NOT NULL, details TEXT, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS reprimands (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 issuer_id INTEGER NOT NULL, reason TEXT NOT NULL, media TEXT NOT NULL,
 active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL,
 removed_by INTEGER, removed_reason TEXT, removed_at TEXT);
CREATE INDEX IF NOT EXISTS idx_reprimands_active ON reprimands(user_id, active);
CREATE TABLE IF NOT EXISTS promo_codes (
 id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT NOT NULL UNIQUE COLLATE NOCASE,
 user_id INTEGER NOT NULL, role_id INTEGER, application_id INTEGER, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS persistent_messages (key TEXT PRIMARY KEY, channel_id INTEGER NOT NULL, message_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sync_history (
 id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL,
 operation TEXT NOT NULL, outcome TEXT NOT NULL, details TEXT, created_at TEXT NOT NULL);
"""


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class Database:
    def __init__(self, path: str):
        self.path = str(path)
        self.db = None
        self._write_lock = asyncio.Lock()

    async def connect(self):
        if self.db is not None:
            return
        Path(self.path).expanduser().resolve().parent.mkdir(parents=True, exist_ok=True)
        connection = await aiosqlite.connect(self.path)
        try:
            connection.row_factory = aiosqlite.Row
            await connection.execute("PRAGMA journal_mode=WAL")
            await connection.execute("PRAGMA busy_timeout=5000")
            await connection.executescript(SCHEMA)
            await connection.commit()
        except Exception:
            await connection.close()
            raise
        self.db = connection

    async def close(self):
        if self.db is not None:
            await self.db.close()
            self.db = None

    def _require_connection(self):
        if self.db is None:
            raise RuntimeError("База данных не подключена. Сначала вызови Database.connect().")

    async def create_application(self, kind, guild_id, user_id, payload):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("BEGIN IMMEDIATE")
            try:
                async with self.db.execute("SELECT value FROM counters WHERE kind=?", (kind,)) as cur:
                    row = await cur.fetchone()
                number = (row["value"] if row else 0) + 1
                await self.db.execute(
                    "INSERT INTO counters(kind,value) VALUES(?,?) ON CONFLICT(kind) DO UPDATE SET value=excluded.value",
                    (kind, number),
                )
                cur = await self.db.execute(
                    "INSERT INTO applications(kind,number,guild_id,user_id,payload,submitted_at) VALUES(?,?,?,?,?,?)",
                    (kind, number, guild_id, user_id, payload, utc_now()),
                )
                await self.db.commit()
                return cur.lastrowid, number
            except Exception:
                await self.db.rollback()
                raise

    async def set_application_channel(self, app_id, channel_id):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("UPDATE applications SET channel_id=? WHERE id=?", (channel_id, app_id))
            await self.db.commit()

    async def mark_application_failed(self, app_id, reason):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("UPDATE applications SET status='failed', reason=? WHERE id=? AND status='pending'", (str(reason)[:1000], app_id))
            await self.db.commit()

    async def get_application(self, app_id):
        self._require_connection()
        async with self.db.execute("SELECT * FROM applications WHERE id=?", (app_id,)) as cur:
            return await cur.fetchone()

    async def pending_applications(self):
        self._require_connection()
        async with self.db.execute("SELECT * FROM applications WHERE status='pending' AND channel_id IS NOT NULL") as cur:
            return await cur.fetchall()

    async def recover_processing_applications(self):
        """Возвращает в очередь заявки, обработка которых оборвалась при выключении процесса."""
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "UPDATE applications SET status='pending', reviewer_id=NULL, reason='Автоматически возвращена в очередь после перезапуска' WHERE status='processing'"
            )
            await self.db.commit()

    async def claim_application(self, app_id, actor_id, reason=None):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("BEGIN IMMEDIATE")
            try:
                cur = await self.db.execute(
                    "UPDATE applications SET status='processing', reviewer_id=?, reason=? WHERE id=? AND status='pending'",
                    (actor_id, reason, app_id),
                )
                if cur.rowcount != 1:
                    await self.db.rollback()
                    return False
                await self.db.commit()
                return True
            except Exception:
                await self.db.rollback()
                raise

    async def finish_application(self, app_id, action, actor_id, reason=None):
        self._require_connection()
        now = utc_now()
        async with self._write_lock:
            await self.db.execute("BEGIN IMMEDIATE")
            try:
                cur = await self.db.execute(
                    "UPDATE applications SET status=?,reviewed_at=?,reviewer_id=?,reason=? WHERE id=? AND status='processing'",
                    (action, now, actor_id, reason, app_id),
                )
                if cur.rowcount != 1:
                    await self.db.rollback()
                    return False
                await self.db.execute(
                    "INSERT INTO actions(application_id,action,actor_id,details,created_at) VALUES(?,?,?,?,?)",
                    (app_id, action, actor_id, reason, now),
                )
                await self.db.commit()
                return True
            except Exception:
                await self.db.rollback()
                raise

    async def release_application(self, app_id, reason):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "UPDATE applications SET status='pending', reviewer_id=NULL, reason=? WHERE id=? AND status='processing'",
                (str(reason)[:1000], app_id),
            )
            await self.db.commit()

    async def save_message(self, key, channel_id, message_id):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "INSERT INTO persistent_messages(key,channel_id,message_id) VALUES(?,?,?) "
                "ON CONFLICT(key) DO UPDATE SET channel_id=excluded.channel_id,message_id=excluded.message_id",
                (key, channel_id, message_id),
            )
            await self.db.commit()

    async def get_message(self, key):
        self._require_connection()
        async with self.db.execute("SELECT * FROM persistent_messages WHERE key=?", (key,)) as cur:
            return await cur.fetchone()

    async def get_setting(self, key):
        self._require_connection()
        async with self.db.execute("SELECT value FROM settings WHERE key=?", (key,)) as cur:
            row = await cur.fetchone()
            return row["value"] if row else None

    async def set_setting(self, key, value):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, str(value)),
            )
            await self.db.commit()

    async def add_reprimand(self, user_id, issuer_id, reason, media, maximum=3):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("BEGIN IMMEDIATE")
            try:
                async with self.db.execute("SELECT COUNT(*) AS n FROM reprimands WHERE user_id=? AND active=1", (user_id,)) as cur:
                    count = (await cur.fetchone())["n"]
                if count >= maximum:
                    await self.db.rollback()
                    return None, count
                await self.db.execute(
                    "INSERT INTO reprimands(user_id,issuer_id,reason,media,created_at) VALUES(?,?,?,?,?)",
                    (user_id, issuer_id, reason, media, utc_now()),
                )
                await self.db.commit()
                return True, count + 1
            except Exception:
                await self.db.rollback()
                raise

    async def count_reprimands(self, user_id):
        self._require_connection()
        async with self.db.execute("SELECT COUNT(*) AS n FROM reprimands WHERE user_id=? AND active=1", (user_id,)) as cur:
            return (await cur.fetchone())["n"]

    async def remove_reprimand(self, user_id, actor_id, reason):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("BEGIN IMMEDIATE")
            try:
                async with self.db.execute(
                    "SELECT id FROM reprimands WHERE user_id=? AND active=1 ORDER BY id DESC LIMIT 1", (user_id,)
                ) as cur:
                    row = await cur.fetchone()
                if not row:
                    await self.db.rollback()
                    return None, 0
                await self.db.execute(
                    "UPDATE reprimands SET active=0,removed_by=?,removed_reason=?,removed_at=? WHERE id=? AND active=1",
                    (actor_id, reason, utc_now(), row["id"]),
                )
                await self.db.commit()
                return row["id"], await self.count_reprimands(user_id)
            except Exception:
                await self.db.rollback()
                raise

    async def promo_exists(self, code):
        self._require_connection()
        async with self.db.execute("SELECT 1 FROM promo_codes WHERE code=? COLLATE NOCASE", (code,)) as cur:
            return await cur.fetchone() is not None

    async def save_promo(self, code, user_id, role_id, app_id):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "INSERT INTO promo_codes(code,user_id,role_id,application_id,created_at) VALUES(?,?,?,?,?)",
                (code, user_id, role_id, app_id, utc_now()),
            )
            await self.db.commit()

    async def delete_promo_for_application(self, app_id):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute("DELETE FROM promo_codes WHERE application_id=?", (app_id,))
            await self.db.commit()

    async def log_sync(self, user_id, operation, outcome, details=""):
        self._require_connection()
        async with self._write_lock:
            await self.db.execute(
                "INSERT INTO sync_history(user_id,operation,outcome,details,created_at) VALUES(?,?,?,?,?)",
                (user_id, operation, outcome, details, utc_now()),
            )
            await self.db.commit()
