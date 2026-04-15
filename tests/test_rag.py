import pytest
from backend.app.services.rag import ingest, retrieve
from backend.app.core.exceptions import RobotsDisallowedError

@pytest.mark.asyncio
async def test_ingest_and_retrieve():
    url = "https://www.gutenberg.org/files/1342/1342-h/1342-h.htm"
    run_id = "test_run_xyz"
    
    try:
        result = await ingest(url, run_id)
        assert result["chunks_count"] > 0
        assert result["collection"] == f"run_{run_id}"
        
        chunks = await retrieve("Darcy", run_id, top_k=2)
        assert len(chunks) > 0
        assert isinstance(chunks[0], str)
    except RobotsDisallowedError:
        pytest.skip("Gutenberg blocked scraping via robots.txt")

@pytest.mark.asyncio
async def test_robots_disallowed():
    # A site known to heavily restrict scraping
    with pytest.raises(RobotsDisallowedError):
        await ingest("https://twitter.com/search?q=test", "test_run_blocked")
