import asyncio
from app.common.database import AsyncSessionLocal, engine, Base
from app.common.models import Affiliate, Offer


async def seed():
    print("Seeding database...")

    # For development, we drop and recreate all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        # Check if already seeded
        from sqlalchemy import select

        res = await db.execute(select(Affiliate))
        if res.scalars().first():
            print("Database already seeded.")
            return

        # Add initial data
        affiliates = [
            Affiliate(
                id="11111111-1111-4111-a111-111111111111", name="Top Traffic LLC"
            ),
            Affiliate(
                id="22222222-2222-4222-a222-222222222222", name="Marketing Experts"
            ),
        ]
        offers = [
            Offer(id="33333333-3333-4333-a333-333333333333", name="Slimming Tea"),
            Offer(id="44444444-4444-4444-a444-444444444444", name="Gamer Chair"),
        ]

        db.add_all(affiliates)
        db.add_all(offers)
        await db.commit()
        print("Seed complete.")


if __name__ == "__main__":
    asyncio.run(seed())
