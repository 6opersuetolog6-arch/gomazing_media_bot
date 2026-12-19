import json
import discord
from discord.ext import commands
from discord import app_commands

from services.permissions import require_admin
from services.embed_builder import embed
from services.channel_config import CHANNELS, get_channel, parse_channel_id, set_channel
from utils.constants import CHAPTERS, now


class _ChannelModal(discord.ui.Modal):
    fields = ()

    def __init__(self, bot):
        super().__init__()
        self.bot = bot

    async def on_submit(self, interaction: discord.Interaction):
        if not interaction.guild:
            return await interaction.response.send_message("Настройка доступна только на сервере.", ephemeral=True)
        changed, errors = [], []
        for key, field in self.fields:
            raw = str(getattr(self, field)).strip()
            if not raw:
                continue
            try:
                channel_id = parse_channel_id(raw)
                await set_channel(self.bot, interaction.guild, key, channel_id)
                changed.append(f"{CHANNELS[key]}: {'не задан' if not channel_id else f'<#{channel_id}>'}")
            except (ValueError, discord.Forbidden, discord.HTTPException) as exc:
                errors.append(f"**{CHANNELS[key]}:** {exc if isinstance(exc, ValueError) else 'канал сохранён, но Discord не разрешил выдать права руководящим ролям'}")
        lines = []
        if changed:
            lines.append("Сохранено:\n" + "\n".join(changed))
        if errors:
            lines.append("Ошибки:\n" + "\n".join(errors))
        if not lines:
            lines.append("Ничего не изменено. Пустые поля сохраняют прежние настройки.")
        await interaction.response.send_message("\n\n".join(lines), ephemeral=True)


class CoreChannelsModal(_ChannelModal, title="Основные каналы GOMAZING"):
    applications = discord.ui.TextInput(label="Заявки на медиа", placeholder="ID или #канал", required=False, max_length=22)
    information = discord.ui.TextInput(label="Информация", placeholder="ID или #канал", required=False, max_length=22)
    regulation = discord.ui.TextInput(label="Регламент", placeholder="ID или #канал", required=False, max_length=22)
    reports = discord.ui.TextInput(label="Отчёты", placeholder="ID или #канал", required=False, max_length=22)
    logs = discord.ui.TextInput(label="Логи", placeholder="ID или #канал", required=False, max_length=22)
    fields = (("media_applications", "applications"), ("information", "information"), ("regulation", "regulation"), ("reports", "reports"), ("logs", "logs"))


class ExtraChannelsModal(_ChannelModal, title="Дополнительные каналы GOMAZING"):
    salary = discord.ui.TextInput(label="Зарплаты", placeholder="ID или #канал", required=False, max_length=22)
    help_channel = discord.ui.TextInput(label="Помощь", placeholder="ID или #канал", required=False, max_length=22)
    promo = discord.ui.TextInput(label="Промокоды", placeholder="ID или #канал", required=False, max_length=22)
    archive = discord.ui.TextInput(label="Архив", placeholder="ID или #канал", required=False, max_length=22)
    tasks = discord.ui.TextInput(label="Задания", placeholder="ID или #канал", required=False, max_length=22)
    fields = (("salary", "salary"), ("help", "help_channel"), ("promo", "promo"), ("archive", "archive"), ("tasks", "tasks"))


class ChannelSettingsView(discord.ui.View):
    def __init__(self, bot):
        super().__init__(timeout=300)
        self.bot = bot

    @discord.ui.button(label="Основные каналы", style=discord.ButtonStyle.primary, emoji="⚙️")
    async def core(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        await interaction.response.send_modal(CoreChannelsModal(self.bot))

    @discord.ui.button(label="Дополнительные каналы", style=discord.ButtonStyle.secondary, emoji="🗂️")
    async def extra(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        await interaction.response.send_modal(ExtraChannelsModal(self.bot))

    @discord.ui.button(label="Показать настройки", style=discord.ButtonStyle.success, emoji="📋")
    async def show(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        role_rows = []
        role_map = (
            ("Project Developer", self.bot.settings.project_developer_role_id),
            ("Project Manager", self.bot.settings.project_manager_role_id),
            ("PR Manager", self.bot.settings.pr_manager_role_id),
            ("Deputy PR Manager", self.bot.settings.deputy_pr_manager_role_id),
        )
        for label, role_id in role_map:
            role = interaction.guild.get_role(role_id) if role_id else None
            role_rows.append(f"**{label}:** {role.mention if role else 'ID не задан / роль не найдена'}")
        rows = ["**Роли полного доступа**", *role_rows, "", "**Каналы**"]
        for key, label in CHANNELS.items():
            channel = await get_channel(self.bot, interaction.guild, key)
            rows.append(f"**{label}:** {channel.mention if channel else 'не задан'}")
        await interaction.response.send_message("\n".join(rows), ephemeral=True)


class Management(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="панель", description="Открыть панель управления GOMAZING 2.0 MEDIA BOT")
    async def panel(self, interaction: discord.Interaction):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        if interaction.guild is None:
            return await interaction.response.send_message("Панель доступна только на сервере.", ephemeral=True)
        description = (
            "**Панель руководства**\n"
            "Настройте каналы, в которых бот публикует панели заявок, информацию, регламент, отчёты и служебные сообщения.\n\n"
            "В поля можно вставлять ID канала или упоминание `#канал`. Пустые поля не меняют настройки, `0` очищает привязку.\n\n"
            "Полный доступ ко всем функциям бота имеют роли Project Developer, Project Manager, PR Manager и Deputy PR Manager."
        )
        await interaction.response.send_message(embed=embed("GOMAZING 2.0 • Панель управления", description), view=ChannelSettingsView(self.bot), ephemeral=True)

    @app_commands.command(name="регламент_изменить", description="Создать или изменить главу регламента")
    async def regulation(self, interaction: discord.Interaction, глава: int, заголовок: str, текст: str):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        if not 1 <= глава <= 10:
            return await interaction.response.send_message("Номер главы: от 1 до 10.", ephemeral=True)
        await self.bot.db.execute(
            "INSERT INTO regulations(chapter,title,body,updated_at) VALUES(?,?,?,?) "
            "ON CONFLICT(chapter) DO UPDATE SET title=excluded.title,body=excluded.body,updated_at=excluded.updated_at",
            (глава, заголовок[:100], текст[:3500], now()),
        )
        await self.bot.audit.record("regulation_updated", interaction.user.id, details={"chapter": глава})
        channel = await get_channel(self.bot, interaction.guild, "regulation") if interaction.guild else None
        if channel:
            await channel.send(embed=embed(f"Глава {глава}. {заголовок[:100]}", текст[:4000]))
        await interaction.response.send_message("Глава сохранена." + (f" Опубликована в {channel.mention}." if channel else " Канал регламента пока не настроен."), ephemeral=True)

    @app_commands.command(name="регламент", description="Показать главу регламента")
    async def show_regulation(self, interaction: discord.Interaction, глава: int):
        if not 1 <= глава <= 10:
            return await interaction.response.send_message("Номер главы: от 1 до 10.", ephemeral=True)
        row = await self.bot.db.fetchone("SELECT * FROM regulations WHERE chapter=?", (глава,))
        if not row:
            return await interaction.response.send_message(f"Глава {глава}: {CHAPTERS[глава - 1]}. Текст ещё не добавлен.", ephemeral=True)
        await interaction.response.send_message(embed=embed(row["title"], row["body"]), ephemeral=True)

    @app_commands.command(name="помощь_запрос", description="Зарегистрировать запрос помощи")
    async def help_request(self, interaction: discord.Interaction, игровой_ник: str, что_нужно: str, комментарий: str = ""):
        payload = {"nick": игровой_ник[:64], "need": что_нужно[:500], "comment": комментарий[:1000]}
        await self.bot.db.execute(
            "INSERT INTO help_requests(user_id,payload,created_at) VALUES(?,?,?)",
            (str(interaction.user.id), json.dumps(payload, ensure_ascii=False), now()),
        )
        channel = await get_channel(self.bot, interaction.guild, "help") if interaction.guild else None
        if channel:
            await channel.send(embed=embed("Запрос помощи", f"От: {interaction.user.mention}\nИгровой ник: **{payload['nick']}**\nЗапрос: {payload['need']}\nКомментарий: {payload['comment'] or '—'}"))
        await interaction.response.send_message("Запрос зарегистрирован." + (f" Руководство уведомлено в {channel.mention}." if channel else ""), ephemeral=True)

    @app_commands.command(name="помощь_решение", description="Рассмотреть запрос помощи")
    async def help_decide(self, interaction: discord.Interaction, номер: int, одобрить: bool, причина: str = ""):
        try:
            require_admin(interaction.user)
        except PermissionError as exc:
            return await interaction.response.send_message(str(exc), ephemeral=True)
        cur = await self.bot.db.execute(
            "UPDATE help_requests SET status=?,reviewer_id=?,reason=? WHERE id=? AND status='pending'",
            ("approved" if одобрить else "rejected", str(interaction.user.id), причина[:500], номер),
        )
        if cur.rowcount != 1:
            return await interaction.response.send_message("Запрос не найден или закрыт.", ephemeral=True)
        await self.bot.audit.record("help_request_decision", interaction.user.id, details={"id": номер, "approved": одобрить, "reason": причина})
        await interaction.response.send_message("Решение сохранено.", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Management(bot))
