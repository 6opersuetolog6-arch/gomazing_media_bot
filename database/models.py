"""SQLite schema. IDs are stored as TEXT to avoid integer-width surprises."""
SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS schema_version(version INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS counters(name TEXT PRIMARY KEY, value INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS config(key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS members(user_id TEXT PRIMARY KEY, guild_id TEXT NOT NULL, game_nick TEXT NOT NULL, real_name TEXT NOT NULL DEFAULT '', platform TEXT NOT NULL, level INTEGER NOT NULL DEFAULT 1, joined_at TEXT NOT NULL, promo_code TEXT, videos INTEGER NOT NULL DEFAULT 0, views INTEGER NOT NULL DEFAULT 0, streams INTEGER NOT NULL DEFAULT 0, quality REAL NOT NULL DEFAULT 0, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS applications(id INTEGER PRIMARY KEY AUTOINCREMENT, number INTEGER UNIQUE NOT NULL, kind TEXT NOT NULL, user_id TEXT NOT NULL, game_nick TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', created_at TEXT NOT NULL, closed_at TEXT, reviewer_id TEXT, decision_reason TEXT, channel_id TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_application ON applications(user_id, kind) WHERE status='pending';
CREATE TABLE IF NOT EXISTS promo_codes(code TEXT PRIMARY KEY COLLATE NOCASE, user_id TEXT NOT NULL, game_nick TEXT NOT NULL, platform_url TEXT NOT NULL, created_at TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL, level INTEGER NOT NULL, platform TEXT NOT NULL, active INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS issued_tasks(id INTEGER PRIMARY KEY AUTOINCREMENT, task_id INTEGER, user_id TEXT NOT NULL, title_snapshot TEXT NOT NULL, description_snapshot TEXT NOT NULL, week_key TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'issued', issued_at TEXT NOT NULL, FOREIGN KEY(task_id) REFERENCES tasks(id));
CREATE UNIQUE INDEX IF NOT EXISTS unique_weekly_task_issue ON issued_tasks(task_id,user_id,week_key) WHERE task_id IS NOT NULL;
CREATE TABLE IF NOT EXISTS reports(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, week_key TEXT NOT NULL, game_nick TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', created_at TEXT NOT NULL, reviewer_id TEXT, reason TEXT, UNIQUE(user_id, week_key));
CREATE TABLE IF NOT EXISTS warnings(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, reason TEXT NOT NULL, issuer_id TEXT NOT NULL, created_at TEXT NOT NULL, removed_at TEXT, remover_id TEXT, removal_reason TEXT);
CREATE TABLE IF NOT EXISTS promotions(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, old_level INTEGER NOT NULL, new_level INTEGER NOT NULL, reason TEXT NOT NULL, actor_id TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS salary_requests(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, week_key TEXT NOT NULL, game_nick TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', reward TEXT, reviewer_id TEXT, created_at TEXT NOT NULL, fulfilled_at TEXT, fulfiller_id TEXT, UNIQUE(user_id, week_key));
CREATE TABLE IF NOT EXISTS help_requests(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', created_at TEXT NOT NULL, reviewer_id TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS blacklist(user_id TEXT PRIMARY KEY, game_nick TEXT NOT NULL, reason TEXT NOT NULL, actor_id TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, actor_id TEXT, subject_id TEXT, action TEXT NOT NULL, details TEXT NOT NULL, created_at TEXT NOT NULL, channel_id TEXT, sent INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS content_stats(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id TEXT NOT NULL, kind TEXT NOT NULL, amount INTEGER NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL, reviewer_id TEXT);
CREATE TABLE IF NOT EXISTS regulations(chapter INTEGER PRIMARY KEY, title TEXT NOT NULL, body TEXT NOT NULL, updated_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS outbox(id INTEGER PRIMARY KEY AUTOINCREMENT, operation TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'pending', attempts INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL);
"""
