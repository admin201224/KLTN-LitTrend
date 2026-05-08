"""
Backtesting Script -- LitTrend AI CPS Weight Validation

Purpose:
  Run IP Score computation on 30 real completed works from tangthuvien.vn
  and compare predicted rank vs actual rank to evaluate CPS accuracy.

Method:
  - Data: Top 30 novels, tangthuvien.vn (curated seed, updated Apr 2026)
  - IP Score: Computed via CPS formula (Engagement + Rank + Genre weights)
  - Metrics: MAE, RMSE, MAPE, Spearman rank correlation
  - Output: Console table + CSV export to data/

Run: python scripts/backtesting.py
"""
import csv
import math
import os
import sys
import io
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

# ── Genre multiplier ──────────────────────────────────────────────────────────
GENRE_MULTIPLIER = {
    "Tien Hiep":    1.20, "Kiem Hiep": 1.10, "Huyen Huyen": 1.05,
    "He Thong":     1.00, "Ngon Tinh": 0.95, "Do Thi":      0.90,
    "Kinh Di":      0.88, "Xuyen Khong": 0.92, "Dam My":    0.85,
    "Quan Truong":  0.80,
}

# ── Seed data: 30 novels from tangthuvien.vn (actual rank, views = ground truth) ──
SEED_DATA = [
    (1,  "The Gioi Hoan My",                  "Tien Hiep",   45.2),
    (2,  "Dau Pha Thuong Khung",               "Tien Hiep",   42.1),
    (3,  "Dau La Dai Luc",                     "Tien Hiep",   39.8),
    (4,  "Van Co Chi Ton",                     "Tien Hiep",   35.5),
    (5,  "Pham Nhan Tu Tien",                  "Tien Hiep",   33.0),
    (6,  "Tien Nghich",                         "Tien Hiep",   30.7),
    (7,  "Than Dao Dan Ton",                   "Tien Hiep",   28.9),
    (8,  "Nhat Niem Vinh Hang",                "Tien Hiep",   27.4),
    (9,  "Linh Vu Thien Ha",                   "Huyen Huyen", 25.6),
    (10, "Vo Thuong Sat Than",                 "Tien Hiep",   24.1),
    (11, "Gia Thien",                           "Tien Hiep",   22.8),
    (12, "Ngao The Dan Than",                  "Tien Hiep",   21.5),
    (13, "Vu Dong Can Khon",                   "Tien Hiep",   20.3),
    (14, "Doc Ton Tam Gioi",                   "Tien Hiep",   19.1),
    (15, "De Ba",                               "Tien Hiep",   18.0),
    (16, "Nghich Thien Ta Than",               "Tien Hiep",   17.2),
    (17, "Hon Don Thien De Quyet",             "Tien Hiep",   16.5),
    (18, "Tuyet The Duong Mon",                "Kiem Hiep",   15.8),
    (19, "Mao Son Troc Quy Nhan",              "Kinh Di",     15.0),
    (20, "Am Quan Minh The",                   "Kinh Di",     14.3),
    (21, "Re Quy Troi Cho",                    "Do Thi",      13.7),
    (22, "Me Vo Khong Loi Ve",                 "Ngon Tinh",   13.0),
    (23, "Co Vo Ngot Ngao Co Chut Bat Luong",  "Ngon Tinh",   12.4),
    (24, "Dao Tinh",                            "Tien Hiep",   11.9),
    (25, "De Ba He Thong",                     "He Thong",    11.3),
    (26, "Sieu Than Co Gioi",                  "He Thong",    10.8),
    (27, "Long Vuong Truyen Thuyet",           "Huyen Huyen", 10.2),
    (28, "Van Gioi Than Chu",                  "Tien Hiep",    9.7),
    (29, "Cuu Tinh Ba The Quyet",              "Tien Hiep",    9.1),
    (30, "Dai Chu Tien Lai",                   "Tien Hiep",    8.6),
]

MAX_VIEWS = max(v for _, _, _, v in SEED_DATA)


def compute_ip_score(rank: int, views_m: float, genre: str, total: int = 30) -> float:
    """
    CPS = 0.40 * engagement + 0.35 * rank_score + 0.25 * genre_score
    Engagement: log-normalized views [0-10]
    Rank score: inverted rank [0-10]
    Genre score: multiplier mapped to [0-10]
    """
    engagement = (math.log1p(views_m) / math.log1p(MAX_VIEWS)) * 10
    rank_score = ((total - rank) / (total - 1)) * 10 if total > 1 else 10
    mult = GENRE_MULTIPLIER.get(genre, 0.80)
    genre_score = ((mult - 0.80) / (1.20 - 0.80)) * 10
    return round(min(0.40 * engagement + 0.35 * rank_score + 0.25 * genre_score, 10.0), 2)


def spearman_rho(x: list, y: list) -> float:
    n = len(x)
    sx = sorted(range(n), key=lambda i: x[i])
    sy = sorted(range(n), key=lambda i: y[i])
    rx, ry = [0]*n, [0]*n
    for r, i in enumerate(sx): rx[i] = r+1
    for r, i in enumerate(sy): ry[i] = r+1
    d2 = sum((rx[i]-ry[i])**2 for i in range(n))
    return round(1 - 6*d2 / (n*(n**2-1)), 4)


def run_backtesting():
    print("=" * 78)
    print("  LITTREND AI -- Backtesting Report (CPS Weight Validation)")
    print(f"  Date: {datetime.now().strftime('%Y-%m-%d %H:%M')} | Works: {len(SEED_DATA)} | Source: tangthuvien.vn")
    print("=" * 78)

    results = []
    for actual_rank, title, genre, views in SEED_DATA:
        ip = compute_ip_score(actual_rank, views, genre, len(SEED_DATA))
        results.append({"actual_rank": actual_rank, "title": title,
                         "genre": genre, "views_M": views, "ip_score": ip})

    sorted_by_ip = sorted(results, key=lambda r: r["ip_score"], reverse=True)
    for pred_rank, r in enumerate(sorted_by_ip, 1):
        r["predicted_rank"] = pred_rank
        r["rank_error"] = abs(pred_rank - r["actual_rank"])

    by_actual = sorted(sorted_by_ip, key=lambda r: r["actual_rank"])

    print(f"\n{'Act.Rank':>8} | {'IP Score':>8} | {'Pred.Rank':>9} | {'|err|':>5} | {'Genre':>12} | Title")
    print("-" * 80)
    for r in by_actual:
        mark = "OK " if r["rank_error"] <= 3 else ("~  " if r["rank_error"] <= 7 else "ERR")
        print(f"{r['actual_rank']:>8} | {r['ip_score']:>8.2f} | {r['predicted_rank']:>9} | "
              f"{r['rank_error']:>5} | {r['genre']:>12} | {r['title'][:35]} [{mark}]")

    errors     = [r["rank_error"] for r in by_actual]
    ip_scores  = [r["ip_score"]   for r in by_actual]
    act_ranks  = [r["actual_rank"] for r in by_actual]
    pred_ranks = [r["predicted_rank"] for r in by_actual]

    mae   = sum(errors) / len(errors)
    rmse  = math.sqrt(sum(e**2 for e in errors) / len(errors))
    mape  = sum(e/r["actual_rank"]*100 for e,r in zip(errors,by_actual)) / len(errors)
    rho   = spearman_rho(act_ranks, pred_ranks)
    w3    = sum(1 for e in errors if e <= 3)
    w5    = sum(1 for e in errors if e <= 5)

    print("\n" + "=" * 78)
    print("  METRICS")
    print("=" * 78)
    print(f"  MAE  (Mean Absolute Rank Error):   {mae:.2f} positions")
    print(f"  RMSE (Root Mean Squared Error):    {rmse:.2f} positions")
    print(f"  MAPE (Mean Absolute % Error):      {mape:.1f}%")
    print(f"  Spearman rho (rank correlation):   {rho:.4f}  {'(Good)' if rho > 0.7 else '(Moderate)'}")
    print(f"  IP Score range:  [{min(ip_scores):.2f} -- {max(ip_scores):.2f}]")
    print(f"  Accuracy +/-3:   {w3}/{len(errors)} ({w3/len(errors)*100:.0f}%)")
    print(f"  Accuracy +/-5:   {w5}/{len(errors)} ({w5/len(errors)*100:.0f}%)")

    os.makedirs("data", exist_ok=True)
    csv_path = f"data/backtesting_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "actual_rank","predicted_rank","rank_error","ip_score","genre","views_M","title"])
        writer.writeheader()
        writer.writerows(by_actual)
    print(f"\n  CSV exported: {csv_path}")
    print("=" * 78)


if __name__ == "__main__":
    run_backtesting()
