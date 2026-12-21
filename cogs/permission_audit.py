import logging
import discord
from discord.ext import commands

log = logging.getLogger("media_team")


class PermissionAudit(commands.Cog):
    """Проверяет доступы бота, роли и иерархию Discord после подключения."""

    def __init__(self, bot):
        self.bot = bot
        self._checked = False

    @commands.Cog.listener()
    async def on_ready(self):
        if self._checked:
            return
        self._checked = True
        cfg = self.bot.cfg
        main = self.bot.get_guild(cfg.main_guild_id)
        second = self.bot.get_guild(cfg.second_guild_id)
        if main is None or second is None:
            log.error("Проверка прав: бот должен состоять в обоих серверах. Основной=%s, второй=%s", bool(main), bool(second))
            return

        problems = []
        main_bot = main.me
        second_bot = second.me
        if main_bot is None or second_bot is None:
            problems.append("Не удалось определить участника бота на одном из серверов")
        else:
            if not main_bot.guild_permissions.manage_channels:
                problems.append("На основном сервере боту нужно право Manage Channels")
            if not main_bot.guild_permissions.manage_roles:
                problems.append("На основном сервере боту нужно право Manage Roles")
            if not second_bot.guild_permissions.manage_roles:
                problems.append("На втором сервере боту нужно право Manage Roles")

        required_main_roles = {
            "PR Manager": cfg.pr_manager_role_id,
            "Deputy PR Manager": cfg.deputy_pr_manager_role_id,
            "PR Assistant": cfg.pr_assistant_role_id,
            "Media 1": cfg.media_level_1_role_id,
            "Media 2": cfg.media_level_2_role_id,
            "Media 3": cfg.media_level_3_role_id,
            "Twitch": cfg.twitch_role_id,
            "YouTube": cfg.youtube_role_id,
            "TikTok": cfg.tiktok_role_id,
        }
        for name, role_id in required_main_roles.items():
            if main.get_role(role_id) is None:
                problems.append(f"На основном сервере не найдена роль {name} ({role_id})")

        assignable_ids = {cfg.media_level_1_role_id, *cfg.platform_roles.values()}
        if main_bot is not None:
            for role_id in assignable_ids:
                role = main.get_role(role_id)
                if role and main_bot.top_role <= role:
                    problems.append(f"Роль бота должна быть выше роли {role.name} ({role.id})")

        sync_role = second.get_role(cfg.second_media_role_id)
        if sync_role is None:
            problems.append(f"На втором сервере не найдена роль синхронизации ({cfg.second_media_role_id})")
        elif second_bot is not None and second_bot.top_role <= sync_role:
            problems.append(f"На втором сервере роль бота должна быть выше {sync_role.name} ({sync_role.id})")

        required_channels = {
            "заявки": cfg.application_channel_id,
            "еженедельные задания": cfg.weekly_tasks_channel_id,
            "регламент": cfg.regulations_channel_id,
            "выговоры": cfg.reprimands_channel_id,
            "промокоды": cfg.promo_channel_id,
            "помощь": cfg.assistance_channel_id,
            "информация о зарплате": cfg.salary_info_channel_id,
            "заявки на зарплату": cfg.salary_application_channel_id,
        }
        for name, channel_id in required_channels.items():
            channel = main.get_channel(channel_id)
            if channel is None:
                try:
                    channel = await main.fetch_channel(channel_id)
                except discord.HTTPException:
                    channel = None
            if not isinstance(channel, discord.TextChannel):
                problems.append(f"Канал «{name}» не найден или не является текстовым ({channel_id})")
            elif main_bot is not None:
                perms = channel.permissions_for(main_bot)
                for perm in ("view_channel", "send_messages", "embed_links", "read_message_history"):
                    if not getattr(perms, perm):
                        problems.append(f"В канале «{name}» боту не хватает права {perm}")

        for name, category_id in (("заявки", cfg.application_category_id), ("архив", cfg.archive_category_id)):
            category = main.get_channel(category_id)
            if category is None:
                try:
                    category = await main.fetch_channel(category_id)
                except discord.HTTPException:
                    category = None
            if not isinstance(category, discord.CategoryChannel):
                problems.append(f"Категория «{name}» не найдена или имеет неверный тип ({category_id})")

        if problems:
            log.error("Проверка Discord-доступов обнаружила %s проблему(ы):\n- %s", len(problems), "\n- ".join(problems))
        else:
            log.info("Проверка Discord-доступов пройдена: роли, каналы, категории и иерархия в порядке")


async def setup(bot):
    await bot.add_cog(PermissionAudit(bot))
