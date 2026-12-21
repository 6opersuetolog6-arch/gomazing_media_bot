import asyncio
import tempfile
from pathlib import Path
from database import Database


async def run_checks():
    with tempfile.TemporaryDirectory() as tmp:
        db_path = Path(tmp) / "nested" / "autocreated.sqlite3"
        db = Database(str(db_path))
        await db.connect()
        assert db_path.exists(), "SQLite file was not created automatically"

        app1, number1 = await db.create_application("media", 1, 10, '{"nick":"one"}')
        app2, number2 = await db.create_application("media", 1, 11, '{"nick":"two"}')
        assert (number1, number2) == (1, 2), "Application counter is not sequential"
        assert await db.claim_application(app1, 100)
        assert not await db.claim_application(app1, 101), "Double claim should be rejected"
        assert await db.finish_application(app1, "approved", 100)
        assert not await db.claim_application(app1, 102), "Reviewed application must not be claimable"

        assert await db.claim_application(app2, 101)
        for uid in (200, 201):
            for i in range(3):
                ok, count = await db.add_reprimand(uid, 1, f"reason {i}", "youtube", maximum=3)
                assert ok and count == i + 1
            ok, count = await db.add_reprimand(uid, 1, "extra", "youtube", maximum=3)
            assert not ok and count == 3, "Maximum active reprimands must be enforced atomically"

        await db.save_promo("MASON", 10, 500, app1)
        assert await db.promo_exists("mason"), "Promo lookup must be case-insensitive"
        try:
            await db.save_promo("mason", 11, 501, app2)
        except Exception:
            pass
        else:
            raise AssertionError("Duplicate promo code must be rejected by SQLite UNIQUE")
        await db.delete_promo_for_application(app1)
        assert not await db.promo_exists("MASON"), "Promo rollback must remove the application promo"

        await db.close()
        # Повторное подключение должно сохранить данные и автоматически восстановить processing.
        db = Database(str(db_path))
        await db.connect()
        await db.recover_processing_applications()
        row = await db.get_application(app2)
        assert row["status"] == "pending", "Processing application must recover after restart"
        app3, number3 = await db.create_application("media", 1, 12, '{"nick":"three"}')
        assert number3 == 3, "Counter must persist across database reconnect"
        await db.close()


if __name__ == "__main__":
    asyncio.run(run_checks())
    print("DATABASE TESTS: OK")
