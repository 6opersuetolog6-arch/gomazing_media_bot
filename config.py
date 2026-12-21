import os
from dataclasses import dataclass
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


def env_int(name: str) -> int:
    value = os.getenv(name, "").strip()
    if not value.isdigit() or int(value) <= 0:
        raise RuntimeError(f"В .env отсутствует корректный положительный числовой параметр {name}")
    return int(value)


def project_path(value: str) -> str:
    path = Path(value).expanduser()
    return str(path if path.is_absolute() else BASE_DIR / path)


@dataclass(frozen=True)
class Config:
    token: str
    main_guild_id: int
    second_guild_id: int
    second_media_role_id: int
    application_channel_id: int
    application_category_id: int
    archive_category_id: int
    weekly_tasks_channel_id: int
    regulations_channel_id: int
    reprimands_channel_id: int
    promo_channel_id: int
    assistance_channel_id: int
    salary_info_channel_id: int
    salary_application_channel_id: int
    pr_manager_role_id: int
    deputy_pr_manager_role_id: int
    pr_assistant_role_id: int
    media_level_1_role_id: int
    media_level_2_role_id: int
    media_level_3_role_id: int
    twitch_role_id: int
    youtube_role_id: int
    tiktok_role_id: int
    timezone: str
    weekly_tasks_day: str
    weekly_tasks_hour: int
    weekly_tasks_minute: int
    database_path: str
    log_path: str

    @property
    def management_roles(self):
        return {self.pr_manager_role_id, self.deputy_pr_manager_role_id}

    @property
    def reprimand_roles(self):
        return self.management_roles | {self.pr_assistant_role_id}

    @property
    def media_roles(self):
        return {self.media_level_1_role_id, self.media_level_2_role_id, self.media_level_3_role_id}

    @property
    def platform_roles(self):
        return {"twitch": self.twitch_role_id, "youtube": self.youtube_role_id, "tiktok": self.tiktok_role_id}


def load_config() -> Config:
    token = os.getenv("DISCORD_TOKEN", "").strip()
    if not token or token == "PUT_YOUR_BOT_TOKEN_HERE":
        raise RuntimeError("Заполни DISCORD_TOKEN в файле .env. Остальные ID уже указаны в .env.example.")

    timezone_name = os.getenv("TIMEZONE", "Europe/Moscow").strip()
    try:
        ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise RuntimeError(f"Неизвестный часовой пояс TIMEZONE={timezone_name}") from exc

    day = os.getenv("WEEKLY_TASKS_DAY", "mon").strip().lower()
    if day not in {"mon", "tue", "wed", "thu", "fri", "sat", "sun"}:
        raise RuntimeError("WEEKLY_TASKS_DAY должен быть одним из: mon, tue, wed, thu, fri, sat, sun")
    hour = int(os.getenv("WEEKLY_TASKS_HOUR", "10"))
    minute = int(os.getenv("WEEKLY_TASKS_MINUTE", "0"))
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise RuntimeError("WEEKLY_TASKS_HOUR должен быть 0..23, WEEKLY_TASKS_MINUTE 0..59")

    return Config(
        token=token,
        main_guild_id=env_int("MAIN_GUILD_ID"), second_guild_id=env_int("SECOND_GUILD_ID"),
        second_media_role_id=env_int("SECOND_SERVER_MEDIA_ROLE_ID"),
        application_channel_id=env_int("APPLICATION_CHANNEL_ID"), application_category_id=env_int("APPLICATION_CATEGORY_ID"),
        archive_category_id=env_int("ARCHIVE_CATEGORY_ID"), weekly_tasks_channel_id=env_int("WEEKLY_TASKS_CHANNEL_ID"),
        regulations_channel_id=env_int("REGULATIONS_CHANNEL_ID"), reprimands_channel_id=env_int("REPRIMANDS_CHANNEL_ID"),
        promo_channel_id=env_int("PROMO_CHANNEL_ID"), assistance_channel_id=env_int("ASSISTANCE_CHANNEL_ID"),
        salary_info_channel_id=env_int("SALARY_INFO_CHANNEL_ID"), salary_application_channel_id=env_int("SALARY_APPLICATION_CHANNEL_ID"),
        pr_manager_role_id=env_int("PR_MANAGER_ROLE_ID"), deputy_pr_manager_role_id=env_int("DEPUTY_PR_MANAGER_ROLE_ID"),
        pr_assistant_role_id=env_int("PR_ASSISTANT_ROLE_ID"), media_level_1_role_id=env_int("MEDIA_LEVEL_1_ROLE_ID"),
        media_level_2_role_id=env_int("MEDIA_LEVEL_2_ROLE_ID"), media_level_3_role_id=env_int("MEDIA_LEVEL_3_ROLE_ID"),
        twitch_role_id=env_int("TWITCH_ROLE_ID"), youtube_role_id=env_int("YOUTUBE_ROLE_ID"), tiktok_role_id=env_int("TIKTOK_ROLE_ID"),
        timezone=timezone_name, weekly_tasks_day=day, weekly_tasks_hour=hour, weekly_tasks_minute=minute,
        database_path=project_path(os.getenv("DATABASE_PATH", "data/media_team.sqlite3")),
        log_path=project_path(os.getenv("LOG_PATH", "logs/bot.log")),
    )
