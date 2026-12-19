from datetime import datetime, timezone
ADMIN_KEYS = ("developer_role_id", "admin_role_id", "manager_role_id", "deputy_role_id")
PLATFORM_ROLES = {"TikTok":"tiktok_role_id", "YouTube":"youtube_role_id", "Twitch":"twitch_role_id"}
LEVEL_ROLES = {1:"media_1_role_id", 2:"media_2_role_id", 3:"media_3_role_id"}
CHAPTERS = ["Общие положения", "Обязанности медиа", "Требования к контенту", "Недельные задания", "Правила использования промокодов", "Выплаты и награды", "Система выговоров", "Повышения и понижения", "Правила общения с руководством", "Ответственность участников"]
def now(): return datetime.now(timezone.utc).isoformat()
def week_key(): return datetime.now(timezone.utc).strftime("%G-W%V")

