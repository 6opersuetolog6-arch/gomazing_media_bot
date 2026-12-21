import json
import re
import discord
from utils import valid_url, valid_age, normalize_platform

class BaseModal(discord.ui.Modal):
    async def submit_app(self, interaction, kind, payload, title, fields):
        if interaction.guild_id != self.bot.cfg.main_guild_id:
            await interaction.response.send_message("Эта форма доступна только на основном сервере.", ephemeral=True)
            return
        await interaction.response.defer(ephemeral=True, thinking=True)
        app_id = None
        try:
            app_id, number = await self.bot.db.create_application(kind, interaction.guild_id, interaction.user.id, json.dumps(payload, ensure_ascii=False))
            channel = await self.bot.app_service.create_channel(kind, app_id, number, interaction.user, payload, title, fields)
        except Exception as exc:
            import logging
            logging.getLogger("media_team").exception("Ошибка создания заявки")
            if app_id is not None:
                await self.bot.db.mark_application_failed(app_id, str(exc))
            await interaction.followup.send("Не удалось создать заявку. Ошибка записана в журнал.", ephemeral=True)
            return
        await interaction.followup.send(f"Заявка №{number:04d} создана: {channel.mention}", ephemeral=True)

class MediaModal(BaseModal):
    def __init__(self, bot):
        super().__init__(title="Заявка в Media Team")
        self.bot = bot
        self.nick = discord.ui.TextInput(label="Ваш никнейм", max_length=80)
        self.age = discord.ui.TextInput(label="Возраст IRL", max_length=2)
        self.platform = discord.ui.TextInput(label="Площадка (TikTok / Twitch / YouTube)", max_length=20)
        self.url = discord.ui.TextInput(label="Ссылка на канал", max_length=200)
        for item in (self.nick, self.age, self.platform, self.url): self.add_item(item)

    async def on_submit(self, interaction):
        platform = normalize_platform(str(self.platform.value))
        if not str(self.nick.value).strip() or not valid_age(str(self.age.value).strip()) or not platform or not valid_url(str(self.url.value)):
            await interaction.response.send_message("Проверьте поля: возраст от 14 до 99, площадка только TikTok/Twitch/YouTube, ссылка должна быть корректной.", ephemeral=True)
            return
        payload = {"nick": str(self.nick.value).strip(), "age": int(self.age.value), "platform": platform, "url": str(self.url.value).strip()}
        labels = [("Никнейм", payload["nick"]), ("Возраст IRL", payload["age"]), ("Площадка", platform.upper()), ("Канал", payload["url"])]
        await self.submit_app(interaction, "media", payload, "Заявка в Media Team", labels)

class PromoModal(BaseModal):
    def __init__(self, bot):
        super().__init__(title="Заявка на промокод")
        self.bot = bot
        self.nick = discord.ui.TextInput(label="Ваш ник", max_length=80)
        self.code = discord.ui.TextInput(label="Желаемый промокод", max_length=24)
        self.url = discord.ui.TextInput(label="Ссылка на канал", max_length=200)
        for item in (self.nick, self.code, self.url): self.add_item(item)

    async def on_submit(self, interaction):
        code = str(self.code.value).strip()
        if not str(self.nick.value).strip() or not re.fullmatch(r"[A-Za-z0-9_-]{3,24}", code) or not valid_url(str(self.url.value)):
            await interaction.response.send_message("Ник и ссылка обязательны. Промокод: 3–24 символа, латиница, цифры, _ или -.", ephemeral=True)
            return
        if await self.bot.db.promo_exists(code):
            await interaction.response.send_message("Такой промокод уже зарегистрирован.", ephemeral=True)
            return
        payload = {"nick": str(self.nick.value).strip(), "code": code, "url": str(self.url.value).strip()}
        await self.submit_app(interaction, "promo", payload, "Заявка на регистрацию промокода", [("Ник", payload["nick"]), ("Промокод", code), ("Канал", payload["url"])])

class AssistanceModal(BaseModal):
    def __init__(self, bot):
        super().__init__(title="Запрос помощи")
        self.bot = bot
        self.nick = discord.ui.TextInput(label="Ваш ник", max_length=80)
        self.help_text = discord.ui.TextInput(label="В чем заключается помощь?", style=discord.TextStyle.paragraph, max_length=900)
        self.url = discord.ui.TextInput(label="Ссылка на канал", max_length=200)
        for item in (self.nick, self.help_text, self.url): self.add_item(item)

    async def on_submit(self, interaction):
        if not str(self.nick.value).strip() or not str(self.help_text.value).strip() or not valid_url(str(self.url.value)):
            await interaction.response.send_message("Заполните все поля и укажите корректную ссылку.", ephemeral=True); return
        payload = {"nick": str(self.nick.value).strip(), "help": str(self.help_text.value).strip(), "url": str(self.url.value).strip()}
        await self.submit_app(interaction, "assistance", payload, "Запрос помощи Media Team", [("Ник", payload["nick"]), ("Необходимая помощь", payload["help"]), ("Канал", payload["url"])])

class SalaryModal(BaseModal):
    def __init__(self, bot):
        super().__init__(title="Заявка на заработную плату")
        self.bot = bot
        self.nick = discord.ui.TextInput(label="Ник", max_length=80)
        self.proofs = discord.ui.TextInput(label="Доказательства активности", style=discord.TextStyle.paragraph, max_length=900)
        self.comment = discord.ui.TextInput(label="Комментарий", style=discord.TextStyle.paragraph, max_length=700, required=False)
        for item in (self.nick, self.proofs, self.comment): self.add_item(item)

    async def on_submit(self, interaction):
        if not str(self.nick.value).strip() or not str(self.proofs.value).strip():
            await interaction.response.send_message("Укажите ник и доказательства активности.", ephemeral=True); return
        payload = {"nick": str(self.nick.value).strip(), "proofs": str(self.proofs.value).strip(), "comment": str(self.comment.value).strip() or "Не указан"}
        await self.submit_app(interaction, "salary", payload, "Заявка на заработную плату", [("Ник", payload["nick"]), ("Доказательства", payload["proofs"]), ("Комментарий", payload["comment"])])
