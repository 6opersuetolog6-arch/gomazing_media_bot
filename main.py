import asyncio, logging, discord
from discord.ext import commands
from config import settings
from database import Database
from services.audit_service import AuditService
from services.task_scheduler import TaskScheduler
from utils.constants import week_key

EXTENSIONS=['applications','promo','tasks','reports','salary','warnings','promotions','profiles','statistics','ranking','blacklist','archive','management','logs']
class MediaBot(commands.Bot):
 def __init__(self):
  intents=discord.Intents.default(); intents.members=True; intents.guilds=True
  super().__init__(command_prefix='!',intents=intents)
  self.settings=settings; self.week_key=week_key; self.db=None; self.audit=None; self.scheduler=None
 async def setup_hook(self):
  self.db=await Database().connect(); self.audit=AuditService(self)
  for ext in EXTENSIONS:
   try: await self.load_extension(f'cogs.{ext}')
   except Exception: logging.exception('Не удалось загрузить модуль %s',ext)
  if settings.guild_id:
   guild=discord.Object(id=settings.guild_id); self.tree.copy_global_to(guild=guild); await self.tree.sync(guild=guild)
  else: await self.tree.sync()
  self.scheduler=TaskScheduler(self); self.scheduler.start()
 async def on_ready(self):
  logging.info('Бот подключён: %s (%s)',self.user,self.user.id)
  await self.audit.flush_pending()
  await self.ensure_server()
 async def ensure_server(self):
  guild=self.get_guild(settings.guild_id) if settings.guild_id else None
  if not guild: return
  categories=['ИНФОРМАЦИЯ','ЗАЯВКИ','АРХИВ','AUDIT SYSTEM']
  for name in categories:
   if not discord.utils.get(guild.categories,name=name): await guild.create_category(name)
  audit=discord.utils.get(guild.categories,name='AUDIT SYSTEM')
  for name in ['заявки-логи','промокоды-логи','зарплаты-логи','наказания-логи','повышения-логи','действия-руководства','системные-логи']:
   if not discord.utils.get(guild.text_channels,name=name): await guild.create_text_channel(name,category=audit)
  info=discord.utils.get(guild.text_channels,name='информация')
  if not info:
   cat=discord.utils.get(guild.categories,name='ИНФОРМАЦИЯ'); info=await guild.create_text_channel('информация',category=cat)
  marker='GOMAZING_MEDIA_INFO_V1'
  async for msg in info.history(limit=50):
   if msg.author==self.user and msg.content==marker: break
  else:
   from services.embed_builder import embed
   text='Уважаемый игрок! Объявляем набор на должность МЕДИА-ПАРТНЁРА проекта GOMAZING 2.0!\n\nТребования: возраст от 14 лет, грамотность, ответственность, умение работать в команде. Ориентир по статистике: от 100 подписчиков и 300 просмотров на видео; возможны исключения за качество контента. Нужна регулярная публикация видео или стримов.\n\nПартнёрам доступны персональный промокод, награды за активность и поддержка пиар-команды. Присоединяйся к GOMAZING 2.0!'
   await info.send(content=marker,embed=embed('Набор в медиа GOMAZING 2.0',text))
 async def close(self):
  if self.scheduler: self.scheduler.stop()
  if self.db: await self.db.close()
  await super().close()
async def main():
 logging.basicConfig(level=logging.INFO,format='%(asctime)s %(levelname)s %(name)s: %(message)s')
 if not settings.token or settings.token=='PUT_YOUR_BOT_TOKEN_HERE': raise RuntimeError('Укажите DISCORD_TOKEN в .env')
 bot=MediaBot()
 async with bot: await bot.start(settings.token)
if __name__=='__main__': asyncio.run(main())
