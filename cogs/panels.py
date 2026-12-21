import discord
from discord.ext import commands
from views.common import PublicPanelView
from utils import premium_embed, GOLD

class Panels(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._panels_ready = False

    async def ensure_panel(self, key, channel_id, embed, view=None):
        channel = self.bot.get_channel(channel_id)
        if not isinstance(channel, discord.TextChannel):
            raise RuntimeError(f"Канал {channel_id} недоступен")
        saved = await self.bot.db.get_message(key)
        if saved:
            try:
                existing = await channel.fetch_message(saved["message_id"])
                if view is not None:
                    await existing.edit(view=view)
                return
            except discord.NotFound:
                pass
        async for message in channel.history(limit=50):
            if message.author.id == self.bot.user.id and message.embeds and message.embeds[0].title == embed.title:
                if view is not None:
                    await message.edit(view=view)
                await self.bot.db.save_message(key, channel.id, message.id)
                return
        msg = await channel.send(embed=embed, view=view)
        await self.bot.db.save_message(key, channel.id, msg.id)

    @commands.Cog.listener()
    async def on_ready(self):
        if self._panels_ready:
            return
        cfg = self.bot.cfg
        media = premium_embed("Открыт набор в Media Team!", "Уважаемые игроки! В медиа-отдел проекта открыты заявки!\n\nХочешь стать частью команды и продвигать проект своим контентом? Тогда это твой шанс!")
        media.add_field(name="Критерии для вступления", value="• Возраст от 14 лет.\n• Наличие портфолио.\n• Адекватность, грамотность и активность.\n• От 500 просмотров на видео и 200+ подписчиков (допустимы исключения).\n• Несколько роликов в неделю и желание развиваться вместе с проектом!", inline=False)
        await self.ensure_panel("media_panel", cfg.application_channel_id, media, PublicPanelView(self.bot, "media"))

        promo = premium_embed("Регистрация промокода", "Хочешь получить собственный промокод проекта?\n\nОставь заявку на регистрацию персонального промокода. После рассмотрения руководство проверит указанные данные и примет решение.\n\nПромокод должен быть уникальным и соответствовать правилам проекта.")
        await self.ensure_panel("promo_panel", cfg.promo_channel_id, promo, PublicPanelView(self.bot, "promo"))

        assistance = premium_embed("Запрос помощи от Media Team", "Медиа-отдел может запросить дополнительную помощь для создания качественного контента и продвижения проекта.\n\n**Что можно запросить:**\n• Виртуальную валюту для съемок видео.\n• Автомобиль для создания контента.\n• Закрепленного администратора для проведения съемок.\n• Организационную помощь.\n• Другие ресурсы, необходимые для создания контента.")
        await self.ensure_panel("assistance_panel", cfg.assistance_channel_id, assistance, PublicPanelView(self.bot, "assistance"))

        salary = premium_embed("Подача заявки на заработную плату", "Считаешь, что твоя работа заслуживает вознаграждения?\n\nОставь заявку на получение заработной платы. Укажи свои данные, приложи доказательства активности и дождись решения руководства.\n\nВсе заявки рассматриваются индивидуально.")
        await self.ensure_panel("salary_panel", cfg.salary_application_channel_id, salary, PublicPanelView(self.bot, "salary"))

        salary_info = premium_embed("Система заработной платы Media Team", "Медиа-состав проекта может претендовать на ежемесячное денежное вознаграждение за качественную работу и продвижение проекта.\n\n**Условия получения заработной платы**\nНеобходимо соответствовать хотя бы одному критерию:\n• От 1 000 подписчиков на площадке.\n• Последние 5 видео набрали от 10 000 просмотров каждое.\n• Среднее количество зрителей на стримах составляет от 100 человек.\n\nЗаработная плата выдается один раз в месяц.\n\nРазмер выплаты индивидуально определяет пиар-менеджер с учетом активности, качества контента и вклада участника в развитие проекта.", color=GOLD)
        await self.ensure_panel("salary_info", cfg.salary_info_channel_id, salary_info)

        rules = premium_embed("Регламент Media Team", "Краткие правила работы медиа-состава проекта.")
        chapters = [
            ("Глава I. Общие положения", "Участник представляет проект публично и соблюдает правила площадки и Discord-сервера. Вступление в состав означает согласие с этим регламентом."),
            ("Глава II. Обязанности участников", "Создавайте контент о проекте, поддерживайте связь с руководством и сообщайте заранее, если не можете выполнить запланированную работу."),
            ("Глава III. Контент и активность", "Публикации должны быть связаны с проектом, не нарушать правила платформ и не вводить зрителей в заблуждение. Соблюдайте недельные задания своей площадки."),
            ("Глава IV. Дисциплина и ответственность", "Уважительно общайтесь с игроками и командой. Запрещены оскорбления, слив внутренней информации и использование статуса медиа в личных конфликтах."),
            ("Глава V. Выговоры и исключение", "За нарушения руководство может выдать выговор. При трех активных выговорах вопрос об исключении передается руководству. Решение принимается индивидуально.")
        ]
        for name, value in chapters: rules.add_field(name=name, value=value, inline=False)
        await self.ensure_panel("regulations", cfg.regulations_channel_id, rules)
        self._panels_ready = True

async def setup(bot): await bot.add_cog(Panels(bot))
