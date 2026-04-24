"""
Load Extended Training Data into Market Database
This script seeds additional genre data and analysis samples for model training.
"""
import json
import asyncio
import aiosqlite
from pathlib import Path
from datetime import datetime

async def load_expanded_data():
    """Load expanded genre and analysis data into the market database."""
    
    db_path = Path("data/checkpoints.db")
    seed_dir = Path("data/market_seed")
    
    # Load expanded genres data
    with open(seed_dir / "expanded_genres.json", "r", encoding="utf-8") as f:
        expanded_data = json.load(f)
    
    # Load analysis samples for training
    with open(seed_dir / "analysis_samples.json", "r", encoding="utf-8") as f:
        analysis_samples = json.load(f)
    
    async with aiosqlite.connect(db_path) as db:
        created_at = datetime.utcnow().isoformat()
        
        # Create market_genre_stats table if not exists
        print("📋 Creating market_genre_stats table...")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS market_genre_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                genre TEXT NOT NULL,
                year INTEGER NOT NULL,
                market_share_pct REAL,
                reader_base_millions_cn REAL,
                reader_base_millions_vn REAL,
                new_works_published_thousands REAL,
                ip_conversion_rate_pct REAL,
                top10pct_revenue_min_ty_vnd REAL,
                top10pct_revenue_max_ty_vnd REAL,
                yoy_growth_pct REAL,
                avg_completion_rate_pct REAL,
                source TEXT,
                region TEXT DEFAULT 'CN+VN',
                created_at TEXT NOT NULL,
                UNIQUE(genre, year)
            )
        """)
        for genre_obj in expanded_data["expanded_genres"]:
            genre = genre_obj["genre"]
            for yearly in genre_obj["yearly_data"]:
                try:
                    await db.execute("""
                        INSERT OR REPLACE INTO market_genre_stats (
                            genre, year, market_share_pct, reader_base_millions_cn,
                            reader_base_millions_vn, new_works_published_thousands,
                            ip_conversion_rate_pct, top10pct_revenue_min_ty_vnd,
                            top10pct_revenue_max_ty_vnd, yoy_growth_pct,
                            avg_completion_rate_pct, source, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        genre,
                        yearly["year"],
                        yearly.get("market_share_pct"),
                        yearly.get("reader_base_millions_cn"),
                        yearly.get("reader_base_millions_vn"),
                        yearly.get("new_works_published_thousands"),
                        yearly.get("ip_conversion_rate_pct"),
                        yearly.get("top10pct_revenue_min_ty_vnd"),
                        yearly.get("top10pct_revenue_max_ty_vnd"),
                        yearly.get("yoy_growth_pct"),
                        yearly.get("avg_completion_rate_pct"),
                        yearly.get("source", "iResearch 2024"),
                        created_at
                    ))
                    print(f"  ✓ {genre} ({yearly['year']})")
                except Exception as e:
                    print(f"  ✗ Error inserting {genre}: {e}")
        
        await db.commit()
        print(f"✅ Loaded {len(expanded_data['expanded_genres'])} genres")
        
        # Create analysis samples table if not exists
        print("\n📚 Creating analysis samples table...")
        await db.execute("""
            CREATE TABLE IF NOT EXISTS analysis_samples (
                id TEXT PRIMARY KEY,
                work_title TEXT NOT NULL,
                author TEXT NOT NULL,
                genre TEXT NOT NULL,
                platform TEXT NOT NULL,
                market_fit_score REAL,
                ip_score REAL,
                forecast_confidence REAL,
                sentiment_positive_pct REAL,
                engagement_comments_per_chapter REAL,
                trend_velocity REAL,
                revenue_estimate_min REAL,
                revenue_estimate_max REAL,
                data_json TEXT,
                created_at TEXT NOT NULL,
                UNIQUE(work_title, author)
            )
        """)
        
        # Insert analysis samples
        for sample in analysis_samples["sample_analyses"]:
            try:
                work_id = sample.get("work_id")
                await db.execute("""
                    INSERT OR REPLACE INTO analysis_samples (
                        id, work_title, author, genre, platform,
                        market_fit_score, ip_score, forecast_confidence,
                        sentiment_positive_pct, engagement_comments_per_chapter,
                        trend_velocity, revenue_estimate_min, revenue_estimate_max,
                        data_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    work_id,
                    sample.get("title"),
                    sample.get("author"),
                    sample.get("genre"),
                    sample.get("platform"),
                    sample.get("forecast_analysis", {}).get("predicted_market_fit_score"),
                    sample.get("commerce_analysis", {}).get("ip_score"),
                    sample.get("forecast_analysis", {}).get("confidence_level"),
                    sample.get("trend_analysis", {}).get("sentiment_breakdown", {}).get("positive_pct"),
                    sample.get("trend_analysis", {}).get("reader_engagement_metrics", {}).get("comments_per_chapter"),
                    sample.get("trend_analysis", {}).get("trend_velocity"),
                    sample.get("commerce_analysis", {}).get("ip_sale_estimated_min_ty_vnd"),
                    sample.get("commerce_analysis", {}).get("ip_sale_estimated_max_ty_vnd"),
                    json.dumps(sample),
                    created_at
                ))
                print(f"  ✓ {sample['title']} by {sample['author']}")
            except Exception as e:
                print(f"  ✗ Error: {e}")
        
        await db.commit()
        print(f"✅ Loaded {len(analysis_samples['sample_analyses'])} training samples")
        
        # Verify data
        print("\n🔍 Verification:")
        cursor = await db.execute("SELECT COUNT(*) FROM market_genre_stats")
        genre_count = await cursor.fetchone()
        print(f"  • Genre stats rows: {genre_count[0]}")
        
        cursor = await db.execute("SELECT COUNT(*) FROM analysis_samples")
        sample_count = await cursor.fetchone()
        print(f"  • Analysis samples: {sample_count[0]}")
        
        print("\n✨ Data loading complete!")

if __name__ == "__main__":
    asyncio.run(load_expanded_data())
