"""Force re-seed: clear and reload all genre stats."""
import asyncio
import sys
sys.path.insert(0, '.')

import aiosqlite
from backend.app.core.config import get_settings
from backend.app.services import market_db

async def run():
    settings = get_settings()
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute('DELETE FROM market_genre_stats')
        await db.commit()
        print('Cleared market_genre_stats')

    await market_db.seed_market_data()
    summary = await market_db.get_market_summary()
    genres = summary.get('latest_genre_stats', [])
    print(f'Genres after re-seed: {len(genres)}')
    for g in genres:
        name = g.get('genre', '?')
        yoy = g.get('yoy_growth_pct', 0)
        share = g.get('market_share_pct', 0)
        print(f'  {name}: share={share}%, yoy={yoy}%')

asyncio.run(run())
