"""Re-index market facts into Qdrant market_kb."""
import asyncio
import sys
sys.path.insert(0, '.')

from backend.app.services import market_rag

async def run():
    print('Re-indexing Qdrant market_kb...')
    try:
        count = await market_rag.index_market_facts()
        print(f'Done: {count} facts indexed into market_kb')
    except Exception as e:
        print(f'Error: {e}')

asyncio.run(run())
