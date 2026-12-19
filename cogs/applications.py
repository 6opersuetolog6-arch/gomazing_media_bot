import discord
from discord import app_commands
from discord.ext import commands
from services.embed_builder import embed
from services.permissions import can_review
from utils.validators import clean, valid_url
from utils.helpers import load
from utils.constants import now

class RejectModal(discord.ui.Modal, title="–ü—Ä–∏—á–∏–Ω–∞ –æ—Ç–∫–∞–∑–∞"):
    reason=discord.ui.TextInput(label="–ü—Ä–∏—á–∏–Ω–∞", style=discord.TextStyle.paragraph, max_length=500)
    def __init__(self, cog, number): super().__init__(); self.cog=cog; self.number=number
    async def on_submit(self,interaction): await self.cog.finish(self.number=number,False,str(self.reason))

class ApplicationDecision(discord.ui.View):
    def __init__(self,cog,number):
        self.cog=cog; self.number=number
        self.children[0].custom_id=f'gomazing:app:accept:{number}'
        self.children[1].custom_id=f'gomazing:app:reject:{numer}'
    @discord.ui.button(label="–ü—Ä–∏–Ω—è—Ç—å",style=discord.ButtonStyle.success,custom_id="gomazing:app:accept")
    async def accept(self,interaction,button):
        if not can_review(interaction.user): return await interaction.response.send_message("–ù–µ–¥–æ—Å—Ç–∞—Ç–æ—á–Ω–æ –ø—Ä–∞–≤.",ephemeral=True)
        await self.cog.finish(interaction,self.number,True)
    @discord.ui.button(label="–û—Ç–∫–∞–∑–∞—Ç—å",style=discord.ButtonStyle.danger,custom_id="gomazing:app:reject")
    async def reject(self,interaction,button):
        if not can_review(interaction.user): return await interaction.response.send_message("–ù–µ–¥–æ—Å—Ç–∞—Ç–æ—á–Ω–æ –ø—Ä–∞–≤.",ephemeral=True)
        await interaction.response.send_modal(RejectModal(self.cog,self.number))

class MediaApplicationModal(discord.ui.Modal,title="–ó–∞—è–≤–∫–∞ –≤ –º–µ–¥–∏–∞"):
    nick=discord.ui.TextInput(label="–ò–≥—Ä–æ–≤–æ–π –Ω–∏–∫",max_length=64)
    real=discord.ui.TextInput(label="–ò–º—è –≤ —Ä–µ–∞–ª—å–Ω–æ–π –∂–∏–∑–Ω–∏",max_length=64)
    age=discord.ui.TextInput(label="–í–æ–∑—Ä–∞—Å—Ç",max_length=3)
    link=discord.ui.TextInput(label="–°—Å—ã–ª–∫–∞ –Ω–∞ –ø–ª–∞—Ç—Ñ–æ—Ä–º—É",max_length=500)
    platform=discord.ui.TextInput(label="–ü–ª–∞—Ç—Ñ–æ—Ä–º–∞: TikTok / YouTube / Twitch",max_length=20)
    def __init__(self,cog): super().__init__(); self.cog=cog
    async def on_submit(self,interaction):
        try:
            nick=clean(str(self.nick),64); real=clean(str(self.real),64); age=int(str(self.age)); link=valid_url(str(self.link)); platform=clean(str(self.platform),20).title()
            if age<14 or age>99: raise ValueError¥$¥/¥-Ù`4,4`t`à4-4/¥.Ù-¥-t/H4,tbÙ`¥c4/t-H4/4-t/tc4b4-HM4.Ù-t`ãàäBàYà]õ‹õHõ›[à
	’Z›⁄…À	÷[›]XôIÀ	’⁄]⁄	 NàòZ\ŸHò[YQ\úõ‹ä¥$¥bÙ,t-t`4.4`¥-HZ’⁄À[›UXôH4.4.Ù.⁄]⁄àäBàYà]ÿZ]Ÿ[ãò€ŸÀòõ›ôãôô]⁄€ôJî—SP’Hîì”HõX⁄€\›“TëH\Ÿ\ó⁄YO»ã
›ä[ù\òX›[€ãù\Ÿ\ãöY
K
JNàòZ\ŸHò[YQ\úõ‹ä¥$¥b»4/t,4at/¥-4.4`¥-t`tc4,à4aÙdt`4/t/¥/4`t/Ù.4`t.¥-KàäBàYà]ÿZ]Ÿ[ãò€ŸÀòõ›ôãôô]⁄€ôJî—SP’Hîì”H\Xÿ][€ú»“TëH\Ÿ\ó⁄YO»Së⁄[ôI€YYXI»Së›]\œI‹[ô[ô…»ã
›ä[ù\òX›[€ãù\Ÿ\ãöY
K
JNàòZ\ŸHò[YQ\úõ‹ä¥(»4,¥,4`H4`Ù-¥-H4-t`t`¥c4,4.¥`¥.4,¥/t,4c»4-Ù,4cÙ,¥.¥,àäBàù[Xô\èX]ÿZ]Ÿ[ãò€ŸÀòõ›ôãõô^€ù[Xô\ä	ÿ\Xÿ][€â Bà^[ÿY^…‹ôX[€ò[YIŒúôX[	ÿYŸIŒòYŸK	›\õ	Œõ[öÀ	‹]õ‹õIŒú]õ‹õ_Bà›Z[Z[ù\òX›[€ãô›Z[»ÿ]Y€‹ûOY\ÿ€‹ôù][ÀôŸ]
›Z[òÿ]Y€‹öY\Àò[YOIÙ%Ù$4+Ù$¥&¥&	 Bà›ô\ù‹ö]\œ^Ÿ›Z[ôYò][‹õ€Nô\ÿ€‹ôî\õZ\‹⁄[€ì›ô\ù‹ö]JöY]◊ÿ⁄[õô[Qò[ŸJK[ù\òX›[€ãù\Ÿ\éô\ÿ€‹ôî\õZ\‹⁄[€ì›ô\ù‹ö]JöY]◊ÿ⁄[õô[UùYKŸ[ô€Y\‹ÿYŸ\œUùYJK›Z[õYNô\ÿ€‹ôî\õZ\‹⁄[€ì›ô\ù‹ö]JöY]◊ÿ⁄[õô[UùYKŸ[ô€Y\‹ÿYŸ\œUùYJ_Bàõ‹àöY[àŸ[ãò€ŸÀòõ›úŸ][ô‹ÀòYZ[ó‹õ€W⁄YŒÇàõ€OY›Z[ôŸ]‹õ€JöY
BàYàõ€Nà›ô\ù‹ö]\÷‹õ€WOY\ÿ€‹ôî\õZ\‹⁄[€ì›ô\ù‹ö]JöY]◊ÿ⁄[õô[UùYKŸ[ô€Y\‹ÿYŸ\œUùYJBà⁄[õô[X]ÿZ]›Z[ò‹ôX]W›^ÿ⁄[õô[
à¥-Ù,4cÙ,¥.¥,t/t,t/4-t-4.4,	{number:04d}",category=category,overwrites=overwrites)
            await self.cog.bot.db.execute("INSERT INTO applications(number,kind,user_id,game_nick,payload,created_at,channel_id) VALUES(?,?,?,?,?,?,?,?)",(number,'prome',str(interaction.user.id),"nick,__import__('json').dumps(payload,ensure_ascii=False),nowg(),str(channel.id)))
            e=embed(f"–ó–∞—è–≤–∫–∞ –Ω–∞ –º–µ–¥–∏–∞ ‚Ññ{number:04d}")
            e.add_field(name='–ò–≥—Ä–æ–≤–æ–π –Ω–∏–∫',value=nick,inline=True); e.add_field(name='–ò–º—è',value=real,inline=True); e.add_field(name='–í–æ–∑—Ä–∞—Å—Ç',value=str(age),inline=True); e.add_field(name='–ü–ª–∞—Ç—Ñ–æ—Ä–º–∞',value=platform,inline=True); e.add_field(name='–°—Å—ã–ª–∫–∞',value=link,inline=False); e.add_field(name='–í–∞—è–≤–∏—Ç–µ–ª—å',value=interaction.user.mention,inline=False)
            await channel.send(embed=e,view=ApplicationDecision(self.cog,number)); await interaction.response.send_message(f"–ó–∞—è–≤–∫–∞ ‚Ññ{number:04d} —Å–æ–∑–¥–∞–Ω–∞: {channel.mention}",ephemeral=True)
            await self.cog.bot.audit.record('media_application_created',interaction.user.id,interaction.user.id,{'number':number})
        except (ValueError,TypeError) as exc: await interaction.response.send_message(str(exc),ephemeral=True)

class ApplyView(discord.ui.View):
    def __init__(self,cog): super().__init__(timeout=None); self.cog=cog
    @discord.ui.button(label="–ü–æ–¥–∞—Ç—å –∑–∞—è–≤–∫—É",style=discord.ButtonStyle.primary,custom_id="gomazing:media:apply")
    async def apply(self,interaction,button): await interaction.response.send_modal(MediaApplicationModal(self.cog))

class Applications(commands.Cog):
    def __init__(self,bot): self.bot=bot
    async def finish(self,interaction,number,approved,reason=''):
        row=await self.bot.db.fetchone("SELECT * FROM applications WHERE number=? AND status='pending'",(number,))
        if not row: return await interaction.response.send_message("–ó–∞—è–≤–∫–∞ —É–∂–µ –æ–±—Ä–∞–±–æ—Ç–∞–Ω–∞ –∏–ª–∏ –Ω–µ –Ω–∞–π–¥–µ–Ω–∞.",ephemeral=True)
        if approved:
            member=interaction.guild.get_member(int(row['user_id']))
            if not member: return await interaction.response.send_message("–ó–∞—è–≤–∏—Ç–µ–ª—å –Ω–µ –Ω–∞–π–¥–µ–Ω –Ω–∞ —Å–µ—Ä–≤–µ—Ä–µ. –ó–∞—è–≤–∫–∞ –æ—Å—Ç–∞–≤–ª–µ–Ω–∞ –±–µ–∑ –∑–∞–∫—Ä—ã—Ç–∏—è.",ephemeral=True)
            import json
            payload=json.loads(row['payload']); role_key={'Tiktok':'tiktok_role_id','Youtube':'youtube_role_id','Twitch':'twitch_role_id'}.get(payload.get('platform'))
            role_ids=[self.bot.settings.media_1_role_id,getattr(self.bot.settings,role_key,0) if role_key else 0]
            try:
                roles=[interaction.guild.get_role(x) for x in role_ids if x and interaction.guild.get_role(x)]
                await member.add_roles(*roles,reason=f"–ü—Ä–∏–Ω—è—Ç–∞ –∑–∞—è–≤–∫–∞ GOMAZING ‚Ññ{number}")
            except discord.HTTPException: return await interaction.response.send_message("–ù–µ —É–¥–∞–ª–æ—Å—å –≤—ã–¥–∞—Ç—å —Ä–æ–ª–∏. –ó–∞—è–≤–∫–∞ –Ω–µ –∑–∞–∫—Ä—ã—Ç–∞, –ø–æ–≤—Ç–æ—Ä–∏—Ç–µ –ø–æ—Å–ª–µ –∏—Å–ø—Ä–∞–≤–ª–µ–Ω–∏—è –ø—Ä–∞–≤ –±–æ—Ç–∞.",ephemeral=True)
            await self.bot.db.execute("INSERT INTO members(user_id,guild_id,game_nick,real_name,platform,level,joined_at) VALUES(?,?,?,?,?,1,?) ON CONFLICT(user_id) DO UPDATE SET game_nick=excluded.game_nick,real_name=excluded.real_name,platform=excluded.platform,level=1,joined_at=excluded.joined_at,active=1",(row['user_id'],str(interaction.guild.id),row['game_nick'],payload.get('real_name',''),payload.get('platform',''),now()))
        cur=await self.bot.db.execute("UPDATE applications SET status=?,closed_at=?,reviewer_id=?,decision_reason=? WHERE number=? AND status='pending'",('approved' if approved else 'rejected',now(),str(interaction.user.id),reason,number))
        if cur.rowcount!=1: return await interaction.response.send_message("–ó–∞—è–≤–∫–∞ —É–∂–µ –±—ã–ª–∞ –æ–±—Ä–∞–±–æ—Ç–∞–Ω–∞.",ephemeral=True)
        await self.bot.audit.record('media_application_decision',interaction.user.id,row['user_id'],{'number':number,'approved':approved,'reason':reason})
        await interaction.response.send_message("–†–µ—à–µ–Ω–∏–µ —Å–æ—Ö—Ä–∞–Ω–µ–Ω–æ.",ephemeral=True)
        try: await interaction.guild.get_channel(int(row['channel_id'])).edit(name=f"–∞—Ä—Ö–∏–≤-–º–µ–¥–º–∞-{number:04d}",category=discord.utils.get(guild.categories,name='–ê–†–•–ò–í'))
        except (discord.HTTPException,AttributeError,TypeError): pass
        try:
            user=self.bot.get_user(int(row['user_id'])) or await self.bot.fetch_user(int(row['user_id']))
            await user.send(f"–í–∞—à–∞ –∑–∞—è–≤–∫–∞ GOMAZING 2.0 ‚Ññ{number:04d}: {'–æ–¥–æ–±—Ä–µ–Ω–∞' if approved else '–æ—Ç–∫–ª–æ–Ω–µ–Ω–∞'}. {reason}")
        except discord.HTTPException: pass
    @app_commands.command(name='–∑–∞—è–≤–∫–∏_–ø–∞–Ω–µ–ª—å',description='–û–ø—É–±–ª–∏–∫–æ–≤–∞—Ç—å –ø–∞–Ω–µ–ª—å –ø–æ–¥–∞—á–∏ –∑–∞—è–≤–æ–∫')
    async def publish(self,interaction):
        from services.permissions import require_admin
        try: require_admin.user)
        except PermissionError as e: return await interaction.response.send_message(str(e),ephemeral=True)
        await interaction.response.send_message("–ü–∞–Ω–µ–ª—å –æ–ø—É–±–ª–∏–∫–æ–≤–∞–Ω–∞.",ephemeral=True)
        await interaction.channel.send(embed=embed('–ù–∞–±–æ—Ä –≤ –º–µ–¥–∏–∞ GOMAZING 2.0','–í–æ–∑—Ä–∞—Å—Ç –æ—Ç 14 –ª–µ—Ç, –≥—Ä–∞–º–æ—Ç–Ω–æ—Å—Ç—å, –æ—Ç–≤–µ—Ç—Å—Ç–≤–µ–Ω–Ω–æ—Å—Ç—å, –∞–∫—Ç–∏–≤–Ω–æ—Å—Ç—å –∏ —Ä–µ–≥—É–ª—è—Ä–Ω—ã–π –∫–æ–Ω—Ç–µ–Ω—Ç. –û—Ç 100 –ø–æ–¥–ø–∏—Å—á–∏–∫–æ–≤ –∏ 300 –ø—Ä–æ—Å–º–æ—Ç—Ä–æ–≤ –Ω–∞ –≤–∏–¥–µ–æ; –≤–æ–∑–º–æ–∂–Ω—ã –∏—Å–∫–ª—é—á–µ–Ω–∏—è –∑–∞ –∫–∞—á–µ—Å—Ç–≤–æ –∫–æ–Ω—Ç–µ–Ω—Ç–∞.'),view=ApplyView(self))
    async def cog_load(self):
        self.bot.add_view(ApplyView(self))
        for row in await self.bot.db.fetchall("SELECT number FROM applications WHERE kind='media' AND status='pending'"): self.bot.add_view(ApplicationDecision(self,row['number']))
async def setup(bot): await bot.add_cog(Applications(bot))
