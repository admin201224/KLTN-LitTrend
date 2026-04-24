"""Seed market data into SQLite from within container."""
import asyncio
import sys
sys.path.insert(0, '.')

from backend.app.services import market_db

async def run():
    await market_db.init_market_tables()
    await market_db.seed_market_data()
    summary = await market_db.get_market_summary()
    genres = summary.get('latest_genre_stats', [])
    print(f"Genres in DB: {len(genres)}")
    for g in genres:
        name = g.get('genre', '?')
        share = g.get('market_share_pct', 0)
        yoy = g.get('yoy_growth_pct', 0)
        print(f"  {name}: share={share}%, yoy={yoy}%")

asyncio.run(run())
