import asyncio
import json
import logging
import discord
from utils import premium_embed, staff_allowed
from services.notification_service import dm_user

log = logging.getLogger("media_team")


class ApplicationService:
    def __init__(self, bot):
        self.bot = bot
        self.locks = {}

    def lock_for(self, app_id):
        return self.locks.setdefault(app_id, asyncio.Lock())

    async def create_channel(self, kind, app_id, number, user, payload, title, fields):
        cfg = self.bot.cfg
        guild = self.bot.get_guild(cfg.main_guild_id)
        if guild is None:
            raise RuntimeError("Основной Discord-сервер недоступен боту")
        category = guild.get_channel(cfg.application_category_id)
        if not isinstance(category, discord.CategoryChannel):
            category = await guild.fetch_channel(cfg.application_category_id)
        if not isinstance(category, discord.CategoryChannel):
            raise RuntimeError("Категория заявок не найдена или имеет неверный тип")

        bot_member = guild.me
        if bot_member is None:
            raise RuntimeError("Не удалось определить участника бота на основном сервере")
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            # Явное разрешение обязательно: запрет @everyone иначе может скрыть
            # приватный канал от самого бота, и отправка заявки завершится ошибкой.
            bot_member: discord.PermissionOverwrite(
                view_channel=True, send_messages=True, read_message_history=True,
                manage_messages=True, manage_channels=True, attach_files=True, embed_links=True,
            ),
            user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, attach_files=True, embed_links=True),
        }
        for rid in cfg.management_roles:
            role = guild.get_role(rid)
            if role is None:
                raise RuntimeError(f"Обязательная роль руководства {rid} не найдена на сервере")
            overwrites[role] = discord.PermissionOverwrite(
                view_channel=True, send_messages=True, read_message_history=True,
                manage_messages=True, attach_files=True, embed_links=True,
            )

        # PR Assistant может видеть и обсуждать заявки, а также работать с выговорами,
        # но кнопки одобрения/отказа остаются доступны только PR Manager и Deputy.
        assistant = guild.get_role(cfg.pr_assistant_role_id)
        if assistant is None:
            raise RuntimeError(f"Роль PR Assistant {cfg.pr_assistant_role_id} не найдена на сервере")
        overwrites[assistant] = discord.PermissionOverwrite(
            view_channel=True, send_messages=True, read_message_history=True,
            attach_files=True, embed_links=True,
        )

        channel = await guild.create_text_channel(
            name=f"заявка-на-{kind}-{number:04d}", category=category, overwrites=overwrites,
            reason=f"Создана заявка {kind} №{number}",
        )
        await self.bot.db.set_application_channel(app_id, channel.id)
        embed = premium_embed(title)
        embed.add_field(name="Номер заявки", value=f"#{number:04d}", inline=True)
        for name, value in fields:
            embed.add_field(name=str(name)[:256], value=str(value)[:1024] or "Не указано", inline=False)
        embed.add_field(name="Discord", value=user.mention, inline=True)
        embed.add_field(name="Дата подачи", value=discord.utils.format_dt(discord.utils.utcnow(), "F"), inline=True)
        await channel.send(
            content=f"<@&{cfg.pr_manager_role_id}> <@&{cfg.deputy_pr_manager_role_id}> {user.mention}",
            embed=embed, view=self.bot.make_review_view(app_id, kind),
        )
        await dm_user(self.bot, user.id, f"Ваша заявка №{number:04d} принята и передана руководству Media Team на рассмотрение.")
        return channel

    async def review(self, interaction, app_id, action, reason=None):
        async with self.lock_for(app_id):
            row = await self.bot.db.get_application(app_id)
            if not row or row["status"] != "pending":
                await interaction.response.send_message("Эта заявка уже рассматривается или обработана.", ephemeral=True)
                return
            member = interaction.user
            if not isinstance(member, discord.Member) or not staff_allowed(member, self.bot.cfg.management_roles):
                await interaction.response.send_message("Недостаточно прав. Рассматривать заявки могут только пиар-менеджер и заместитель.", ephemeral=True)
                return

            guild = self.bot.get_guild(row["guild_id"])
            if guild is None:
                await interaction.response.send_message("Не удалось получить основной сервер. Проверьте подключение бота.", ephemeral=True)
                return

            # Подтверждаем interaction до сетевых запросов к Discord и SQLite.
            await interaction.response.defer(ephemeral=True, thinking=True)
            payload = json.loads(row["payload"])
            user = guild.get_member(row["user_id"])
            if user is None:
                try:
                    user = await guild.fetch_member(row["user_id"])
                except discord.NotFound:
                    user = None
                except discord.HTTPException:
                    log.exception("Не удалось загрузить участника %s для заявки #%s", row["user_id"], app_id)
                    await interaction.followup.send("Не удалось получить данные участника из Discord. Повтори попытку позже.", ephemeral=True)
                    return

            if action == "approved" and row["kind"] in {"promo", "media"} and user is None:
                await interaction.followup.send("Пользователь покинул сервер. Заявка не может быть одобрена.", ephemeral=True)
                return

            if not await self.bot.db.claim_application(app_id, member.id, reason):
                await interaction.followup.send("Заявку уже взял на рассмотрение другой сотрудник.", ephemeral=True)
                return

            if action == "approved" and row["kind"] == "promo" and await self.bot.db.promo_exists(payload["code"]):
                await self.bot.db.finish_application(app_id, "conflict", member.id, "Промокод уже занят")
                await interaction.followup.send("Этот промокод уже зарегистрирован. Заявка помечена как конфликтная.", ephemeral=True)
                return

            created_role = None
            assigned_roles = []
            try:
                if action == "approved" and row["kind"] == "media":
                    level = guild.get_role(self.bot.cfg.media_level_1_role_id)
                    platform = payload.get("platform")
                    role_id = self.bot.cfg.platform_roles.get(platform)
                    platform_role = guild.get_role(role_id) if role_id else None
                    if level is None or platform_role is None:
                        raise RuntimeError("Не найдена роль уровня Media или выбранной платформы")
                    await user.add_roles(level, platform_role, reason=f"Одобрена заявка Media Team #{row['number']:04d}")
                    assigned_roles.extend([level, platform_role])
                elif action == "approved" and row["kind"] == "promo":
                    code = payload["code"]
                    created_role = await guild.create_role(name=f"promo:{code}", reason=f"Одобрен промокод пользователя {user}")
                    await user.add_roles(created_role, reason="Одобрен персональный промокод")
                    assigned_roles.append(created_role)
                    await self.bot.db.save_promo(code, user.id, created_role.id, app_id)

                if not await self.bot.db.finish_application(app_id, action, member.id, reason):
                    raise RuntimeError("Не удалось зафиксировать итоговое решение в базе данных")
            except Exception as exc:
                log.exception("Ошибка обработки заявки #%s", app_id)
                # Если промокод успел сохраниться, но финализация заявки упала,
                # удаляем его запись вместе с откатом Discord-роли.
                if row["kind"] == "promo":
                    try:
                        await self.bot.db.delete_promo_for_application(app_id)
                    except Exception:
                        log.exception("Не удалось удалить запись промокода при откате заявки #%s", app_id)
                if assigned_roles and user is not None:
                    try:
                        await user.remove_roles(*assigned_roles, reason="Откат неудачной обработки заявки")
                    except discord.HTTPException:
                        log.exception("Не удалось откатить выданные роли")
                if created_role is not None:
                    try:
                        await created_role.delete(reason="Откат неудачного одобрения заявки")
                    except discord.HTTPException:
                        log.exception("Не удалось удалить временную роль промокода")
                await self.bot.db.release_application(app_id, f"Ошибка обработки: {exc}")
                await interaction.followup.send("Не удалось завершить обработку. Заявка возвращена в очередь, подробности записаны в лог.", ephemeral=True)
                return

            if user:
                message = ("Ваша заявка на помощь рассмотрена. Решение: " + ("одобрена." if action == "approved" else "отклонена.")) if row["kind"] == "assistance" else ("Ваша заявка рассмотрена: " + ("одобрена." if action == "approved" else f"отклонена. Причина: {reason or 'не указана'}"))
                await dm_user(self.bot, row["user_id"], message)

            archive_ok = False
            try:
                channel = guild.get_channel(row["channel_id"]) if row["channel_id"] else None
                if channel is None and row["channel_id"]:
                    channel = await guild.fetch_channel(row["channel_id"])
                if channel is not None:
                    archive = guild.get_channel(self.bot.cfg.archive_category_id)
                    if archive is None:
                        archive = await guild.fetch_channel(self.bot.cfg.archive_category_id)
                    if not isinstance(archive, discord.CategoryChannel):
                        raise RuntimeError("Категория архива не найдена или имеет неверный тип")
                    await channel.edit(category=archive, reason="Заявка рассмотрена")
                    if user:
                        await channel.set_permissions(user, view_channel=False, send_messages=False, read_message_history=False)
                    await channel.send(embed=premium_embed(
                        "Заявка одобрена" if action == "approved" else "Заявка отклонена",
                        f"Ответственный: {member.mention}\nДата: {discord.utils.format_dt(discord.utils.utcnow(), 'F')}\n" + (f"Причина: {reason}" if reason else ""),
                        color=discord.Color.green() if action == "approved" else discord.Color.red(),
                    ))
                    archive_ok = True
            except Exception:
                log.exception("Решение по заявке #%s сохранено, но архивирование Discord-канала не удалось", app_id)
            result = "Решение сохранено. Заявка архивирована." if archive_ok else "Решение сохранено в базе. Не удалось завершить архивирование канала, проверь логи."
            await interaction.followup.send(result, ephemeral=True)
