import discord
import logging

log = logging.getLogger("media_team")

class SynchronizationService:
    def __init__(self, bot): self.bot = bot

    def has_media(self, member):
        return any(role.id in self.bot.cfg.media_roles for role in member.roles)

    async def reconcile_user(self, user_id):
        cfg = self.bot.cfg
        main = self.bot.get_guild(cfg.main_guild_id)
        second = self.bot.get_guild(cfg.second_guild_id)
        if not main or not second:
            return
        try:
            main_member = main.get_member(user_id)
            if main_member is None:
                try:
                    main_member = await main.fetch_member(user_id)
                except discord.NotFound:
                    main_member = None
            second_member = second.get_member(user_id)
            if second_member is None:
                try:
                    second_member = await second.fetch_member(user_id)
                except discord.NotFound:
                    await self.bot.db.log_sync(user_id, "skip", "not_on_second_server")
                    return
            role = second.get_role(cfg.second_media_role_id)
            if role is None:
                await self.bot.db.log_sync(user_id, "error", "second_server_role_missing")
                return
            should_have = bool(main_member and self.has_media(main_member))
            has_role = role in second_member.roles
            if should_have and not has_role:
                await second_member.add_roles(role, reason="Синхронизация Media Team с основным сервером")
                await self.bot.db.log_sync(user_id, "add", "success")
            elif not should_have and has_role:
                await second_member.remove_roles(role, reason="Синхронизация Media Team с основным сервером")
                await self.bot.db.log_sync(user_id, "remove", "success")
        except (discord.Forbidden, discord.HTTPException) as exc:
            log.exception("Ошибка синхронизации пользователя %s", user_id)
            await self.bot.db.log_sync(user_id, "sync", "error", str(exc))

    async def full_sync(self):
        second = self.bot.get_guild(self.bot.cfg.second_guild_id)
        main = self.bot.get_guild(self.bot.cfg.main_guild_id)
        if not second or not main:
            log.error("Один из серверов синхронизации недоступен")
            return
        role = second.get_role(self.bot.cfg.second_media_role_id)
        if role is None:
            log.error("Роль синхронизации на втором сервере не найдена")
            return
        try:
            await second.chunk(cache=True)
            await main.chunk(cache=True)
            for member in list(role.members):
                await self.reconcile_user(member.id)
            for member in list(main.members):
                if self.has_media(member):
                    await self.reconcile_user(member.id)
        except discord.HTTPException:
            log.exception("Первичная синхронизация завершилась с ошибкой")
