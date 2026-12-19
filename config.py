from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    try:
        return int(os.getenv(name, str(default)).strip() or default)
    except (TypeError, ValueError):
        return default


def _role_id(primary: str, legacy: str) -> int:
    """Prefer the new variable, but let a nonzero legacy value survive template defaults."""
    return _int(primary) or _int(legacy)


@dataclass(frozen=True)
class Settings:
    token: str = os.getenv("DISCORD_TOKEN", "").strip()
    guild_id: int = _int("GUILD_ID")
    log_channel_id: int = _int("LOG_CHANNEL_ID")

    # New explicit names, with backward-compatible aliases for the previous .env.
    project_developer_role_id: int = _role_id("PROJECT_DEVELOPER_ROLE_ID", "DEVELOPER_ROLE_ID")
    project_manager_role_id: int = _role_id("PROJECT_MANAGER_ROLE_ID", "ROLE_MANAGER_ID")
    pr_manager_role_id: int = _role_id("PR_MANAGER_ROLE_ID", "ADMIN_ROLE_ID")
    deputy_pr_manager_role_id: int = _role_id("DEPUTY_PR_MANAGER_ROLE_ID", "ROLE_DEPUTY_ID")

    # Legacy fields remain available for older deployments/modules.
    developer_role_id: int = _role_id("PROJECT_DEVELOPER_ROLE_ID", "DEVELOPER_ROLE_ID")
    admin_role_id: int = _role_id("PR_MANAGER_ROLE_ID", "ADMIN_ROLE_ID")
    manager_role_id: int = _role_id("PROJECT_MANAGER_ROLE_ID", "ROLE_MANAGER_ID")
    deputy_role_id: int = _role_id("DEPUTY_PR_MANAGER_ROLE_ID", "ROLE_DEPUTY_ID")
    assistant_role_id: int = _int("ROLE_ASSISTANT_ID")
    media_1_role_id: int = _int("ROLE_MEDIA_1_ID")
    media_2_role_id: int = _int("ROLE_MEDIA_2_ID")
    media_3_role_id: int = _int("ROLE_MEDIA_3_ID")
    tiktok_role_id: int = _int("ROLE_TIKTOK_ID")
    youtube_role_id: int = _int("ROLE_YOUTUBE_ID")
    twitch_role_id: int = _int("ROLE_TWITCH_ID")
    logo_url: str = os.getenv("LOGO_URL", "").strip()
    timezone: str = os.getenv("TIMEZONE", "Europe/Moscow").strip()
    database_path: str = os.getenv("DATABASE_PATH", "database/gomazing.sqlite3").strip()
    backup_dir: str = os.getenv("BACKUP_DIR", "backups").strip()

    @property
    def admin_role_ids(self):
        # These four roles receive full access to every bot management command.
        return tuple(dict.fromkeys(x for x in (
            self.project_developer_role_id,
            self.project_manager_role_id,
            self.pr_manager_role_id,
            self.deputy_pr_manager_role_id,
        ) if x))


settings = Settings()
