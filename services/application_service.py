from utils.constants import now
from utils.helpers import dump
class ApplicationService:
    def __init__(self, bot): self.bot=bot
    async def create(self, kind, user_id, game_nick, payload, channel_id=None):
        number=await self.bot.db.next_number(kind)
        await self.bot.db.execute("INSERT INTO applications(number,kind,user_id,game_nick,payload,created_at,channel_id) VALUES(?,?,?,?,?,?,?)", (number,kind,str(user_id),game_nick,dump(payload),now(),str(channel_id or 0)))
        return number
    async def decide(self, number, reviewer_id, approved, reason=""):
        status='approved' if approved else 'rejected'
        cur=await self.bot.db.execute("UPDATE applications SET status=?,closed_at=?,reviewer_id=?,decision_reason=? WHERE number=? AND status='pending'",(status,now(),str(reviewer_id),reason,number))
        return cur.rowcount == 1

