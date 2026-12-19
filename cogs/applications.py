import discord
from discord import app_commands
from discord.ext import commands
from services.embed_builder import embed
from services.permissions import can_review
from services.channel_config import get_channel
from utils.validators import clean, valid_url
from utils.constants import now

class RejectModal(discord.ui.Modal, title="Причина отказа"):
    reason=discord.ui.TextInput(label="Причина", style=discord.TextStyle.paragraph, max_length=500)
    def __init__(self, cog, number): super().__init__(); self.cog=cog; self.number=number
    async def on_submit(self, interaction): await self.cog.finish(interaction,self.number,False,str(self.reason))

class ApplicationDecision(discord.ui.View):
    def __init__(self,cog,number):
        super().__init__(timeout=None); self.cog=cog; self.number=number
        self.children[0].custom_id=f'gomazing:app:accept:{number}'
        self.children[1].custom_id=f'gomazing:app:reject:{number}'
    @discord.ui.button(label="Принять",style=discord.ButtonStyle.success,custom_id="gomazing:app:accept")
    async def accept(self,interaction,button):
        if not can_review(interaction.user): return await interaction.response.send_message("Недостаточно прав.",ephemeral=True)
        await self.cog.finish(interaction,self.number,True)
    @discord.ui.button(label="Отказать",style=discord.ButtonStyle.danger,custom_id="gomazing:app:reject")
    async def reject(self,interaction,button):
        if not can_review(interaction.user): return await interaction.response.send_message("Недостаточно прав.",ephemeral=True)
        await interaction.response.send_modal(RejectModal(self.cog,self.number))

class MediaApplicationModal(discord.ui.Modal,title="Заявка в медиа"):
    nick=discord.ui.TextInput(label="Игровой ник",max_length=64)
    real=discord.ui.TextInput(label="Имя в реальной жизни",max_length=64)
    age=discord.ui.TextInput(label="Возраст",max_length=3)
    link=discord.ui.TextInput(label="Ссылка на платформу",max_length=500)
    platform=discord.ui.TextInput(label="Платформа: TikTok / YouTube / Twitch",max_length=20)
    def __init__(self,cog): super().__init__(); self.cog=cog
    async def on_submit(self,interaction):
        try:
            nick=clean(str(self.nick),64); real=clean(str(self.real),64); age=int(str(self.age)); link=valid_url(str(self.link)); platform=clean(str(self.platform),20).title()
            if age<14 or age>99: raise ValueError("Возраст должен быть не меньше 14 лет.")
            if platform not in ('Tiktok','Youtube','Twitch'): raise ValueError("Выберите TikTok, YouTube или Twitch.")
            if await self.cog.bot.db.fetchone("SELECT 1 FROM blacklist WHERE user_id=?",(str(interaction.user.id),)): raise ValueError("Вы находитесь в чёрном списке.")
            if await self.cog.bot.db.fetchone("SELECT 1 FROM applications WHERE user_id=? AND kind='media' AND status='pending'",(str(interaction.user.id),)): raise ValueError("У вас уже есть активная заявка.")
            number=await self.cog.bot.db.next_number('application')
            payload={'real_name':real,'age':age,'url':link,'platform':platform}
            guild=interaction.guild
            if guild is None: raise ValueError('Заявку можно подать только на сервере.')
            category=discord.utils.get(guild.categories,name='ЗАЯВКИ')
            bot_member=guild.get_member(self.cog.bot.user.id) if self.cog.bot.user else None
            if bot_member is None: raise ValueError('Не удалось определить участника-бота на сервере.')
            overwrites={guild.default_role:discord.PermissionOverwrite(view_channel=False),interaction.user:discord.PermissionOverwrite(view_channel=True,send_messages=True),bot_member:discord.PermissionOverwrite(view_channel=True,send_messages=True)}
            for rid in self.cog.bot.settings.admin_role_ids:
                role=guild.get_role(rid)
                if role: overwrites[role]=discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True,embed_links=True,attach_files=True,manage_messages=True,manage_channels=True)
            channel=await guild.create_text_channel(f"заявка-на-медиа-{number:04d}",category=category,overwrites=overwrites)
            await self.cog.bot.db.execute("INSERT INTO applications(number,kind,user_id,game_nick,payload,created_at,channel_id) VALUES(?,?,?,?,?,?,?)",(number,'media',str(interaction.user.id),nick,__import__('json').dumps(payload,ensure_ascii=False),now(),str(channel.id)))
            e=embed(f"Заявка на медиа №{number:04d}")
            e.add_field(name='Игровой ник',value=nick,inline=True); e.add_field(name='Имя',value=real,inline=True); e.add_field(name='Возраст',value=str(age),inline=True); e.add_field(name='Платформа',value=platform,inline=True); e.add_field(name='Ссылка',value=link,inline=False); e.add_field(name='Заявитель',value=interaction.user.mention,inline=False)
            await channel.send(embed=e,view=ApplicationDecision(self.cog,number)); await interaction.response.send_message(f"Заявка №{number:04d} создана: {channel.mention}",ephemeral=True)
            await self.cog.bot.audit.record('media_application_created',interaction.user.id,interaction.user.id,{'number':number})
        except (ValueError,TypeError) as exc:
            if not interaction.response.is_done(): await interaction.response.send_message(str(exc),ephemeral=True)
        except discord.Forbidden:
            if not interaction.response.is_done(): await interaction.response.send_message('Боту не хватает прав Manage Channels / Manage Roles или прав на отправку сообщений. Проверьте роль бота и её позицию.',ephemeral=True)
        except discord.HTTPException:
            if not interaction.response.is_done(): await interaction.response.send_message('Discord временно не выполнил запрос. Повторите попытку позже.',ephemeral=True)

class ApplyView(discord.ui.View):
    def __init__(self,cog): super().__init__(timeout=None); self.cog=cog
    @discord.ui.button(label="Подать заявку",style=discord.ButtonStyle.primary,custom_id="gomazing:media:apply")
    async def apply(self,interaction,button): await interaction.response.send_modal(MediaApplicationModal(self.cog))

class Applications(commands.Cog):
    def __init__(self,bot): self.bot=bot
    async def finish(self,interaction,number,approved,reason=''):
        row=await self.bot.db.fetchone("SELECT * FROM applications WHERE number=? AND status='pending'",(number,))
        if not row: return await interaction.response.send_message("Заявка уже обработана или не найдена.",ephemeral=True)
        if approved:
            member=interaction.guild.get_member(int(row['user_id']))
            if not member: return await interaction.response.send_message("Заявитель не найден на сервере. Заявка оставлена без закрытия.",ephemeral=True)
            import json
            payload=json.loads(row['payload']); role_key={'Tiktok':'tiktok_role_id','Youtube':'youtube_role_id','Twitch':'twitch_role_id'}.get(payload.get('platform'))
            role_ids=[self.bot.settings.media_1_role_id,getattr(self.bot.settings,role_key,0) if role_key else 0]
            if not all(role_ids):
                return await interaction.response.send_message('Не настроены обязательные роли Media 1 LVL или платформы. Исправьте ROLE_MEDIA_1_ID и ROLE_TIKTOK_ID / ROLE_YOUTUBE_ID / ROLE_TWITCH_ID.',ephemeral=True)
            try:
                roles=[interaction.guild.get_role(x) for x in role_ids if x and interaction.guild.get_role(x)]
                if len(roles) != len(role_ids):
                    return await interaction.response.send_message('Одна из ролей медиа не найдена на сервере. Заявка не закрыта.',ephemeral=True)
                await member.add_roles(*roles,reason=f"Принята заявка GOMAZING №{number}")
            except discord.HTTPException: return await interaction.response.send_message("Не удалось выдать роли. Заявка не закрыта, повторите после исправления прав бота.",ephemeral=True)
            await self.bot.db.execute("INSERT INTO members(user_id,guild_id,game_nick,real_name,platform,level,joined_at) VALUES(?,?,?,?,?,1,?) ON CONFLICT(user_id) DO UPDATE SET game_nick=excluded.game_nick,real_name=excluded.real_name,platform=excluded.platform,level=1,joined_at=excluded.joined_at,active=1",(row['user_id'],str(interaction.guild.id),row['game_nick'],payload.get('real_name',''),payload.get('platform',''),now()))
        cur=await self.bot.db.execute("UPDATE applications SET status=?,closed_at=?,reviewer_id=?,decision_reason=? WHERE number=? AND status='pending'",('approved' if approved else 'rejected',now(),str(interaction.user.id),reason,number))
        if cur.rowcount!=1: return await interaction.response.send_message("Заявка уже была обработана.",ephemeral=True)
        await self.bot.audit.record('media_application_decision',interaction.user.id,row['user_id'],{'number':number,'approved':approved,'reason':reason})
        await interaction.response.send_message("Решение сохранено.",ephemeral=True)
        try:
            request_channel = interaction.guild.get_channel(int(row['channel_id'] or 0)) if interaction.guild else None
            archive_category = discord.utils.get(interaction.guild.categories,name='АРХИВ') if interaction.guild else None
            if request_channel:
                await request_channel.edit(name=f"архив-медиа-{number:04d}",category=archive_category)
        except (discord.HTTPException,AttributeError,TypeError):
            pass
        archive_channel = await get_channel(self.bot, interaction.guild, 'archive') if interaction.guild else None
        if archive_channel:
            await archive_channel.send(embed=embed(f"Заявка №{number:04d} архивирована", f"Заявитель: <@{row['user_id']}>\nРешение: {'одобрена' if approved else 'отклонена'}\nРассмотрел: {interaction.user.mention}\nПричина: {reason or '—'}"))
        try:
            user=self.bot.get_user(int(row['user_id'])) or await self.bot.fetch_user(int(row['user_id']))
            await user.send(f"Ваша заявка GOMAZING 2.0 №{number:04d}: {'одобрена' if approved else 'отклонена'}. {reason}")
        except discord.HTTPException: pass
    @app_commands.command(name='заявки_панель',description='Опубликовать панель подачи заявок')
    async def publish(self,interaction):
        from services.permissions import require_admin
        try: require_admin(interaction.user)
        except PermissionError as e: return await interaction.response.send_message(str(e),ephemeral=True)
        channel = await get_channel(self.bot, interaction.guild, 'media_applications') if interaction.guild else None
        channel = channel or interaction.channel
        if channel is None: return await interaction.response.send_message('Не удалось определить канал для публикации.', ephemeral=True)
        await channel.send(embed=embed('Набор в медиа GOMAZING 2.0','Возраст от 14 лет, грамотность, ответственность, активность и регулярный контент. От 100 подписчиков и 300 просмотров на видео; возможны исключения за качество контента.'),view=ApplyView(self))
        await interaction.response.send_message(f'Панель опубликована в {channel.mention}.',ephemeral=True)
    async def cog_load(self):
        self.bot.add_view(ApplyView(self))
        for row in await self.bot.db.fetchall("SELECT number FROM applications WHERE kind='media' AND status='pending'"): self.bot.add_view(ApplicationDecision(self,row['number']))
async def setup(bot): await bot.add_cog(Applications(bot))
