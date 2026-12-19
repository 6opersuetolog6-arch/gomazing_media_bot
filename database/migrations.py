from .models import SCHEMA
async def migrate(db):
    await db.executescript(SCHEMA)
    cur = await db.execute("SELECT COUNT(*) FROM schema_version")
    if (await cur.fetchone())[0] == 0:
        await db.execute("INSERT INTO schema_version(version) VALUES(1)")
    await db.commit()
