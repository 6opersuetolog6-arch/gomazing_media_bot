from dataclasses import dataclass
from pathlib import Path
import os
from dotenv import load_dotenv
load_dotenv()

def _int(name: str, default: int = 0) -> int:
    try: return int(os.getenv(name, str(default)))
    except (TypeError, ValueError): return default

@dataclass(frozen=True)
class Settings:
    token: str = os.getenv("DISCORD_TOKEN", "")
    guild_id: int = _int("GUILD_ID")
    log_channel_id: int = _int("LOG_CHANNEL_ID")
    developer_role_id: int = _int("DEVELOPER_ROLE_ID")
    admin_role_id: int = _int("ADMIN_ROLE_ID")
    manager_role_id: int = _int("ROLE_MANAGER_ID")
    deputy_role_id: int = _int("ROLE_DEPUTY_ID")
    assistant_role_id: int = _int("ROLE_ASSISTANT_ID")
    media_1_role_id: int = _int("ROLE_MEDIA_1_ID")
    media_2_role_id: int = _int("ROLE_MEDIA_2_ID")
    media_3_role_id: int = _int("ROLE_MEDIA_3_ID")
    tiktok_role_id: int = _int("ROLE_TIKTOK_ID")
    youtube_role_id: int = _int("ROLE_YOUTUBE_ID")
    twitch_role_id: int = _int("ROLE_TWITCH_ID")
    logo_url: str = os.getenv("LOGO_URL", "")
    timezone: str = os.getenv("TIMEZONE", "Europe/Moscow")
    database_path: str = os.getenv("DATABASE_PATH", "database/gomazing.sqlite3")
    backup_dir: str = os.getenv("BACKUP_DIR", "backups")

    @property
    def admin_role_ids(self):
        return (self.developer_role_id, self.admin_role_id, self.manager_role_id, self.deputy_role_id)

settings = Settings()
