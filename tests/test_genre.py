"""Test genre detection và seed data."""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

from backend.app.services.market_crawler import (
    _guess_genre_from_context,
    _tangthuvien_seed_data,
)

print("=== Genre Detection Test ===")
test_cases = [
    ("Thần Đạo Đan Tôn", "Tiên Hiệp"),
    ("Phàm Nhân Tu Tiên", "Tiên Hiệp"),
    ("Linh Vũ Thiên Hạ", "Tiên Hiệp"),
    ("Mê Vợ Không Lối Về", "Ngôn Tình"),
    ("Cô Vợ Ngọt Ngào Có Chút Bất Lương", "Ngôn Tình"),
    ("Mao Sơn Tróc Quỷ Nhân", "Kinh Dị"),
    ("Âm Quan Minh Thê", "Kinh Dị"),
    ("Đế Bá Hệ Thống", "Hệ Thống"),
    ("Rể Quý Trời Cho", "?"),
    ("Đấu Phá Thương Khung", "Tiên Hiệp"),
    ("Đấu La Đại Lục", "Tiên Hiệp"),
    ("Vạn Cổ Chí Tôn", "Tiên Hiệp"),
]

for title, expected in test_cases:
    detected = _guess_genre_from_context(title)
    ok = "✅" if detected == expected else ("❓" if expected == "?" else "⚠️")
    print(f"  {ok} [{detected:<15}] expected={expected:<15} title={title}")

print("\n=== Seed Data Test ===")
seed = _tangthuvien_seed_data()
print(f"  Total: {len(seed)} novels")
for r in seed[:10]:
    print(f"  #{r['rank']:>2}  [{r['genre']:<15}]  {r['novel_title']}  ({r['monthly_views_millions']}M)")
print(f"  method={seed[0]['scrape_method']}, period={seed[0]['period']}")
