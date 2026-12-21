import discord
from modals.rejection_modal import RejectionModal

class ReviewView(discord.ui.View):
    def __init__(self, bot, app_id, kind):
        super().__init__(timeout=None)
        self.bot, self.app_id, self.kind = bot, app_id, kind
        approve = discord.ui.Button(label="Одобрить", style=discord.ButtonStyle.success, custom_id=f"mt:{kind}:{app_id}:approve")
        reject = discord.ui.Button(label="Отказать", style=discord.ButtonStyle.danger, custom_id=f"mt:{kind}:{app_id}:reject")
        approve.callback = self.approve
        reject.callback = self.reject
        self.add_item(approve)
        self.add_item(reject)

    async def approve(self, interaction):
        await self.bot.app_service.review(interaction, self.app_id, "approved")

    async def reject(self, interaction):
        row = await self.bot.db.get_application(self.app_id)
        if not row or row["status"] != "pending":
            await interaction.response.send_message("Заявка уже обработана.", ephemeral=True)
            return
        member = interaction.user
        from utils import staff_allowed
        if not isinstance(member, discord.Member) or not staff_allowed(member, self.bot.cfg.management_roles):
            await interaction.response.send_message("Недостаточно прав.", ephemeral=True)
            return
        await interaction.response.send_modal(RejectionModal(self.bot, self.app_id, self.kind))

class PublicPanelView(discord.ui.View):
    def __init__(self, bot, panel):
        super().__init__(timeout=None)
        self.bot, self.panel = bot, panel
        labels = {
            "media": "Подать заявку", "promo": "Подать заявку на промокод",
            "assistance": "Подать заявку", "salary": "Подать заявку"
        }
        button = discord.ui.Button(label=labels[panel], style=discord.ButtonStyle.primary, custom_id=f"mt:panel:{panel}")
        button.callback = self.open_modal
        self.add_item(button)

    async def open_modal(self, interaction):
        from modals.application_modals import MediaModal, PromoModal, AssistanceModal, SalaryModal
        modal = {
            "media": MediaModal, "promo": PromoModal,
            "assistance": AssistanceModal, "salary": SalaryModal
        }[self.panel](self.bot)
        await interaction.response.send_modal(modal)
