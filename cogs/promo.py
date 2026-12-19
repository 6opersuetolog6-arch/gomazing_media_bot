import sqlite3
import discord
from discord import app_commands
from discord.ext import commands
from services.embed_builder import embed
from services.permissions import can_review, require_admin
from utils.validators import clean,valid_url,valid_code
from utils.constants import now
from services.channel_config import get_channel
class PromoModal(discord.ui.Modal,title='Регистрация промокода'):
    nick=discord.ui.TextInput(label='Игровой ник',max_length=64); code=discord.ui.TextInput(label='Желаемый промокод',max_length=32); link=discord.ui.TextInput(label='Ссылка на платформу',max_length=500)
    def __init__(self,cog): super().__init__(); self.cog=cog
    async def on_submit(self,i):
        try:
            nick=clean(str(self.nick),64); code=valid_code(str(self.code)); link=valid_url(str(self.link))
            if await self.cog.bot.db.fetchone('SELECT 1 FROM promo_codes WHERE code=?',(code,)): raise ValueError('Этот промокод уже занят.')
            n=await self.cog.bot.db.next_number('application'); await self.cog.bot.db.execute("INSERT INTO applications(number,kind,user_id,game_nick,payload,created_at) VALUES(?,?,?,?,?,?)",(n,'promo',str(i.user.id),nick,__import__('json').dumps({'code':code,'url':link},ensure_ascii=False),now()))
            channel = await get_channel(self.cog.bot, i.guild, 'promo') if i.guild else None
            if channel:
                await channel.send(embed=embed(f'Заявка на промокод №{n:04d}', f'Участник: {i.user.mention}\nИгровой ник: {nick}\nКод: `{code}`\nСсылка: {link}'))
            await i.response.send_message(f'Заявка на промокод №{n:04d} зарегистрирована. Руководство рассмотрит её.',ephemeral=True)
        except ValueError as e: await i.response.send_message(str(e),ephemeral=True)
class PromoView(discord.ui.View):
    def __init__(self,cog): super().__init__(timeout=None); self.cog=cog
    @discord.ui.button(label='Подать заявку',custom_id='gomazing:promo:apply',style=discord.ButtonStyle.primary)
    async def apply(self,i,b): await i.response.send_modal(PromoModal(self.cog))
class Promo(commands.Cog):
    def __init__(self,bot): self.bot=bot
    @app_commands.command(name='промо_панель',description='Опубликовать панель регистрации промокодов')
    async def panel(self,i):
        try: require_admin(i.user)
        except PermissionError as e: return await i.response.send_message(str(e),ephemeral=True)
        channel = await get_channel(self.bot, i.guild, 'promo') if i.guild else None
        channel = channel or i.channel
        if channel is None: return await i.response.send_message('Не удалось определить канал для публикации.', ephemeral=True)
        await channel.send(embed=embed('Регистрация промокода','Подайте заявку на персональный промокод. Код должен быть уникальным.'),view=PromoView(self))
        await i.response.send_message(f'Панель опубликована в {channel.mention}.',ephemeral=True)
    @app_commands.command(name='промо_одобрить',description='Одобрить заявку на промокод')
    async def approve(self,i,номер:int):
        if not can_review(i.user): return await i.response.send_message('Недостаточно прав.',ephemeral=True)
        row=await self.bot.db.fetchone("SELECT * FROM applications WHERE number=? AND kind='promo' AND status='pending'",(номер,))
        if not row: return await i.response.send_message('Заявка не найдена или уже закрыта.',ephemeral=True)
        import json
        p=json.loads(row['payload']);
        try: await self.bot.db.execute('INSERT INTO promo_codes(code,user_id,game_nick,platform_url,created_at) VALUES(?,?,?,?,?)',(p['code'],row['user_id'],row['game_nick'],p['url'],now()))
        except sqlite3.IntegrityError: return await i.response.send_message('Промокод уже занят. Заявка осталась открытой.',ephemeral=True)
        await self.bot.db.execute("UPDATE applications SET status='approved',closed_at=?,reviewer_id=? WHERE number=? AND status='pending'",(now(),str(i.user.id),номер))
        await self.bot.db.execute('UPDATE members SET promo_code=? WHERE user_id=?',(p['code'],row['user_id']))
        await self.bot.audit.record('promo_approved',i.user.id,row['user_id'],{'number':номер,'code':p['code']}); await i.response.send_message('Промокод зарегистрирован.',ephemeral=True)
    async def cog_load(self): self.bot.add_view(PromoView(self))
async def setup(bot): await bot.add_cog(Promo(bot))
