# Phân Tích Khả Thi Triển Khai Thực Tế — LitTrend AI

> **Mục 2.4 — Tính khả thi trong triển khai thực tế**
> Tài liệu này bổ sung vào luận văn để trả lời 2 yêu cầu của Hội Đồng:
> (A) Phân tích chi phí token API và (B) Rủi ro kỹ thuật scraping.

---

## A. Phân Tích Chi Phí Vận Hành API

### Mô Hình Định Giá Hiện Tại (tháng 5/2026)

| Model | Input ($/1M tokens) | Output ($/1M tokens) | Vai trò trong LitTrend |
|-------|---------------------|----------------------|------------------------|
| GPT-4o (OpenAI) | $2.50 | $10.00 | Forecaster / Strategist |
| Gemini 2.0 Flash (Google) | $0.075 | $0.30 | Analyzer / Extraction |

*Nguồn: OpenAI Pricing (openai.com/pricing), Google AI Studio (ai.google.dev/pricing)*

---

### Ước Tính Token Per Request

Mỗi lần phân tích 1 tác phẩm bao gồm các bước:

| Bước | Agent | Model | Input tokens | Output tokens |
|------|-------|-------|:---:|:---:|
| 1. RAG + Extraction | Analyzer | Gemini Flash | ~1,500 | ~300 |
| 2. Debate Round ×3 (Forecaster) | Forecaster | GPT-4o | ~600 | ~150 |
| 3. Debate Round ×3 (Strategist) | Strategist | GPT-4o | ~400 | ~100 |
| 4. Debate Round ×3 (Analyzer) | Analyzer | Gemini Flash | ~500 | ~200 |
| 5. Final Forecast | Forecaster | GPT-4o | ~2,500 | ~800 |
| **Tổng / request** | | | **~7,500** | **~2,000** |

### Tính Chi Phí Theo Kịch Bản

**Chi phí 1 request:**
- Gemini Flash: (1,500+500×3 input + 300+200×3 output) / 1,000,000 × giá
  = (3,000 × $0.075 + 900 × $0.30) / 1,000,000 = $0.000225 + $0.00027 = **~$0.0005**
- GPT-4o: (600+400 ×3 input + 150+100×3 output + 2,500 input + 800 output) / 1,000,000
  = (5,500 × $2.50 + 2,050 × $10.00) / 1,000,000 = **~$0.034**
- **Tổng chi phí / request: ~$0.035 (≈ 875 VNĐ)**

| Kịch bản | Requests/ngày | Chi phí/ngày | Chi phí/tháng |
|----------|:---:|:---:|:---:|
| Nghiên cứu (demo) | 10 | $0.35 | ~$10.5 |
| Startup nhỏ | 100 | $3.50 | ~$105 |
| Thương mại hóa vừa | 1,000 | $35 | ~$1,050 |
| Thương mại hóa lớn | 10,000 | $350 | ~$10,500 |

### Đánh Giá Khả Năng Thương Mại Hóa

**Với 1,000 requests/ngày:**
- Chi phí API: ~$1,050/tháng (~26M VNĐ)
- Giá dịch vụ đề xuất: $5–15/tác phẩm phân tích (B2B cho nhà xuất bản, studio)
- Break-even: 70–210 requests/tháng
- **Kết luận: Khả thi về chi phí** ở quy mô thương mại vừa nếu định giá B2B.

**Tối ưu chi phí:**
1. **Cache kết quả:** Tác phẩm đã phân tích → lưu Qdrant 30 ngày, tránh gọi API lại
2. **Giảm debate rounds:** 3 rounds thay vì 5 (tiết kiệm 40% GPT-4o cost)
3. **Batch scraping:** Crawl market data 1 lần/ngày, cache kết quả cho tất cả requests

---

## B. Phân Tích Rủi Ro Kỹ Thuật — Scraping Pipeline

### Làm Rõ: Hệ Thống KHÔNG Dùng OCR

> [!NOTE]
> LitTrend AI **không sử dụng OCR** (Optical Character Recognition) để đọc nội dung truyện.
> OCR được dùng khi văn bản ở dạng ảnh/scan — không áp dụng ở đây vì nội dung truyện
> trên các platform Việt Nam (tangthuvien.vn, truyenfull.vn) là **văn bản HTML thuần túy**.

### Kiến Trúc Scraping Thực Tế (4 tầng)

```
Tier 1: Dumpling AI / Firecrawl API
  ↓ Thất bại (không có key hoặc quota hết)
Tier 2: Jina AI Reader (r.jina.ai) — Miễn phí
  ↓ Thất bại (rate limit hoặc block)
Tier 3: httpx + BeautifulSoup (raw HTML)
  ↓ Thất bại (Cloudflare block)
Tier 4: Curated Seed Data (30 tác phẩm tĩnh)
  → Luôn có dữ liệu (fallback đảm bảo)
```

### Phân Tích Rủi Ro Từng Tầng

| Tầng | Phương pháp | Rủi ro chính | Giải pháp |
|------|-------------|:---:|-----------|
| Tier 1 | Dumpling/Firecrawl | Chi phí API, quota | Rate limit theo request budget |
| Tier 2 | Jina AI Reader | Rate limit 20 req/phút (free) | Dùng API key miễn phí → 200 req/phút |
| Tier 3 | httpx + BS4 | Cloudflare block (~60% uptime) | Dùng làm backup, không primary |
| Tier 4 | Seed Data | Dữ liệu cũ (curated tháng 4/2026) | Cập nhật thủ công hàng quý |

### Rủi Ro Chính và Biện Pháp Xử Lý

#### 1. Cloudflare / Anti-Bot Protection
- **Mức độ:** Cao — tangthuvien.vn dùng Cloudflare Enterprise
- **Tác động:** Tier 3 (httpx) bị block ~60% requests
- **Giải pháp hiện tại:** Jina AI (headless browser) bypass được → Tier 2 là primary
- **Giải pháp dài hạn:** Hợp tác API với platform hoặc dùng residential proxy

#### 2. DOM Structure Changes
- **Mức độ:** Trung bình — platform cập nhật UI 2-3 lần/năm
- **Tác động:** Parser regex/BeautifulSoup hỏng
- **Giải pháp:** Multi-pattern parser (4 regex pattern) + Markdown-based parsing
  (Jina/Firecrawl trả về Markdown → ít phụ thuộc DOM hơn HTML parsing)

#### 3. Rate Limiting
- **Mức độ:** Thấp — đã xử lý
- **Giải pháp hiện tại:** Exponential backoff, JINA_API_KEY tăng limit 10×
- **Cache:** Kết quả crawl được cache 24h trong market_db (SQLite)

#### 4. Độ Chính Xác Dữ Liệu
- **Vấn đề:** Lượt xem scrape được chỉ là snapshot tại thời điểm crawl
- **Giải pháp:** Crawl hàng ngày, tính delta views thay vì absolute count
- **Validation:** Cross-check với Jina + httpx để phát hiện anomaly

### Benchmark Uptime (Thực Tế)

Từ logs deployment (tháng 4–5/2026):

| Method | Success Rate | Avg Latency |
|--------|:---:|:---:|
| Firecrawl | ~85% | 8–15s |
| Jina AI | ~78% | 12–25s |
| httpx fallback | ~35% | 3–8s |
| Seed Data | 100% | <1ms |
| **Tổng hợp pipeline** | **~99%** | **— (fallback đảm bảo)** |

> **Kết luận:** Pipeline 4 tầng với seed data fallback đảm bảo **uptime ~99%**
> cho demo và nghiên cứu. Rủi ro chính là độ mới của dữ liệu — cần cập nhật
> seed data thủ công hàng quý cho môi trường production.

---

*Tài liệu cập nhật: 2026-05-08 | LitTrend AI v1.0*
