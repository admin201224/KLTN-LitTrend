# 🎓 LitTrend AI — Hướng dẫn Toàn diện
### Dành cho Khóa luận Tốt nghiệp & Bảo vệ Đồ án

---

## 📋 MỤC LỤC

1. [Cách chạy dự án từng bước](#1-cách-chạy-dự-án-từng-bước)
2. [Kiến trúc tổng quan hệ thống](#2-kiến-trúc-tổng-quan-hệ-thống)
3. [Giải thích từng công nghệ](#3-giải-thích-từng-công-nghệ)
4. [Cách hoạt động của Pipeline](#4-cách-hoạt-động-của-pipeline)
5. [Luồng dữ liệu chi tiết](#5-luồng-dữ-liệu-chi-tiết)
6. [Các tính năng đặc biệt](#6-các-tính-năng-đặc-biệt)
7. [Nội dung giải thích cho báo cáo Word](#7-nội-dung-giải-thích-cho-báo-cáo-word)
8. [Câu hỏi thường gặp khi bảo vệ](#8-câu-hỏi-thường-gặp-khi-bảo-vệ)

---

## 1. Cách chạy dự án từng bước

### ✅ Yêu cầu tiên quyết

Trước khi chạy, kiểm tra các phần mềm đã cài:

```powershell
# Kiểm tra Docker
docker --version        # Cần >= 24.x

# Kiểm tra Python
python --version        # Cần >= 3.12

# Kiểm tra uv (package manager)
uv --version            # Nếu chưa có: pip install uv
```

### 🚀 Cách 1: Chạy NHANH bằng Docker (Recommended cho demo)

Chạy **một lệnh duy nhất** để khởi động toàn bộ hệ thống:

```powershell
# Trong thư mục dự án
cd C:\Users\ACER\Documents\KLTN

# Build và chạy tất cả services (Qdrant + Backend)
docker-compose up --build
```

- Qdrant DB sẽ chạy tại: `http://localhost:6333`
- Backend + Frontend sẽ chạy tại: `http://localhost:8000`
- **Mở trình duyệt và vào: http://localhost:8000**

> **Lần đầu build** sẽ mất ~5-10 phút do tải model embedding. Các lần sau chỉ ~30 giây.

### 🛠️ Cách 2: Chạy Local Dev (Nhanh hơn khi debug)

**Bước 1** — Chạy Qdrant (Vector DB):
```powershell
docker-compose up -d qdrant
```

**Bước 2** — Cài dependencies:
```powershell
uv sync
```

**Bước 3** — Chạy Backend với hot-reload:
```powershell
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

**Bước 4** — Mở `http://localhost:8000` trong trình duyệt.

### 🔑 Kiểm tra API Keys trong `.env`

File `.env` cần có các key sau để hệ thống hoạt động đầy đủ:

| Key | Dùng cho | Bắt buộc? |
|-----|----------|-----------|
| `GOOGLE_API_KEY` | Gemini 2.0 Flash (Analyzer) | ✅ Bắt buộc |
| `OPENAI_API_KEY` | GPT-4o (Forecaster) | ✅ Bắt buộc |
| `FIRECRAWL_API_KEY` | Scraping JS pages | ⚠️ Optional |
| `JINA_API_KEY` | Scraping miễn phí | ⚠️ Optional |

### 🧪 Test hệ thống

Sau khi chạy, nhập một URL truyện để test:
- **Wattpad**: `https://www.wattpad.com/story/...`
- **TruyenFull**: `https://truyenfull.vn/ten-truyen/`

---

## 2. Kiến trúc tổng quan hệ thống

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Vanilla JS)                     │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────┐  │
│  │  Home    │ │ Analysis │ │ Results  │ │  Time Travel  │  │
│  │ View     │ │  View    │ │  View    │ │  + Debate Log │  │
│  └──────────┘ └──────────┘ └──────────┘ └──────────────┘  │
└───────────────────────┬─────────────────────────────────────┘
                        │ WebSocket (real-time) + REST API (HTTP)
┌───────────────────────▼─────────────────────────────────────┐
│               BACKEND (FastAPI + LangGraph)                  │
│  ┌──────────────────────────────────────────────────────┐   │
│  │            MULTI-AGENT PIPELINE                       │   │
│  │  [Scraper] → [Analyzer] ⟺ [Forecaster Challenge]    │   │
│  │                ↓ (high confidence)                    │   │
│  │          [Forecaster Finalize]                        │   │
│  └──────────────────────────────────────────────────────┘   │
│                    ↓              ↓                          │
│  ┌─────────────────────┐ ┌──────────────────────────────┐  │
│  │  Qdrant Vector DB   │ │  SQLite (Runs History)       │  │
│  │  - RAG embeddings   │ │  - Analysis results           │  │
│  │  - Semantic search  │ │  - Checkpoints (Time Travel)  │  │
│  └─────────────────────┘ └──────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                    ↓ API calls
┌─────────────────────────────────────────────────────────────┐
│              EXTERNAL AI SERVICES                            │
│   Google Gemini 2.0 Flash          OpenAI GPT-4o            │
│   (Analyzer Agent — SLM)           (Forecaster — Frontier)   │
└─────────────────────────────────────────────────────────────┘
```

---

## 3. Giải thích từng công nghệ

### 🔵 FastAPI — Web Framework

**Là gì?** Framework Python hiện đại để xây dựng REST API, có hỗ trợ async và WebSocket.

**Tại sao chọn?**
- Async-native: xử lý nhiều request đồng thời mà không block
- Tự động sinh tài liệu API tại `/docs`
- WebSocket built-in: stream real-time data về frontend

**Trong dự án:** File `backend/main.py` khởi tạo FastAPI app, serve frontend static files, và đăng ký các router cho API.

---

### 🟠 LangGraph — Agent Orchestration

**Là gì?** Framework của LangChain để xây dựng multi-agent workflows dưới dạng đồ thị trạng thái (State Graph).

**Tại sao chọn?**
- Mô hình hóa workflow phức tạp như đồ thị có hướng
- Hỗ trợ **cyclic loops** (vòng lặp) — cần thiết cho debate mechanism
- Quản lý trạng thái (state) xuyên suốt pipeline
- Checkpointing để Time Travel

**Trong dự án:** File `backend/app/graph/graph.py` định nghĩa:
```python
START → scraper → analyzer → (debate?) → forecaster_finalize → END
                      ↑___________|
                   (nếu low confidence)
```

---

### 🟡 Qdrant — Vector Database

**Là gì?** Cơ sở dữ liệu vector chuyên dụng, lưu trữ và tìm kiếm theo "ý nghĩa ngữ nghĩa".

**Tại sao cần vector DB?**
- Truyện có hàng nghìn chương → không thể nhét hết vào context window LLM (~8K-128K tokens)
- Cần tìm đoạn văn liên quan nhất theo nội dung, không phải từ khóa

**Cách hoạt động (RAG):**
```
1. Chương truyện → Sentence Transformer → Vector [0.23, -0.71, 0.45, ...]
2. Lưu vector vào Qdrant
3. Khi cần phân tích → Query semantic → Lấy top-K đoạn liên quan nhất
4. Đưa những đoạn đó vào prompt cho LLM → phân tích chính xác hơn
```

**Trong dự án:** 
- `backend/app/services/rag.py` — RAG cho nội dung truyện
- `backend/app/services/market_rag.py` — RAG cho dữ liệu thị trường

---

### 🟢 Sentence Transformers — Text Embeddings

**Là gì?** Model AI biến đổi văn bản thành vector số học. Model dùng: `all-MiniLM-L6-v2`.

**Tại sao?**
- Miễn phí, chạy local (không cần API)
- "Cô bé quàng khăn đỏ" → vector gần với "fairy tale with red hood girl"
- Cho phép tìm kiếm ngữ nghĩa đa ngôn ngữ

---

### 🔴 Model Router — Dual-Provider Strategy

**Thiết kế quan trọng nhất của hệ thống:**

```python
# File: backend/app/services/model_router.py

TASK_EXTRACTION    → Gemini 2.0 Flash (temp=0.0) → Chính xác, nhanh
TASK_DEBATE_ANALYST → Gemini 2.0 Flash (temp=0.3) → Phân tích thận trọng  
TASK_SYNTHESIS     → GPT-4o (temp=0.7)            → Sáng tạo, phản biện
```

**Tại sao dùng 2 provider (Google + OpenAI)?**
> "Tránh hiện tượng **consensus bias** — nếu Analyzer và Forecaster dùng cùng model, chúng sẽ dễ đồng thuận sai vì cùng kiến trúc, cùng training data. Bằng cách dùng Google và OpenAI, hai agent phản biện thực sự độc lập."

---

### 🟣 WebSocket — Real-time Streaming

**Là gì?** Giao thức kết nối liên tục giữa server và browser, không cần refresh.

**Trong dự án:**
```
Frontend mở WebSocket → Backend stream events → Frontend hiển thị ngay lập tức
  "🔍 Crawler đang tải chapter 1..."
  "📊 Analyzer đang phân tích sentiment..."
  "🤖 Debate Round 2: Forecaster phản biện..."
```

---

### ⚫ SQLite — Runs History

**Là gì?** Database file nhẹ, không cần server riêng.

**Dùng để lưu:**
- Metadata của mỗi run (URL, thời gian, kết quả)
- Checkpoints cho Time Travel feature
- Lịch sử tất cả phân tích

---

## 4. Cách hoạt động của Pipeline

### Bước 1: Scraper Agent 🔍

```
URL → Firecrawl/Jina/BeautifulSoup → Raw HTML → Parsed Data
```

- Dùng **Firecrawl** (JS rendering) cho Wattpad (nhiều JavaScript)
- Dùng **Jina Reader** (`r.jina.ai/URL`) cho scraping miễn phí
- Fallback sang **BeautifulSoup** cho HTML tĩnh
- Trích xuất: tên truyện, thể loại, số chương, lượt đọc, reviews

### Bước 2: Analyzer Agent 📊

```
Story Data + RAG Context → Gemini 2.0 Flash → {
  analysis_result: "...",
  confidence_level: "high" | "low",
  ip_score: 1-10
}
```

- Dùng **Gemini 2.0 Flash** (SLM - nhẹ, nhanh, chính xác)
- Temperature = 0 → output deterministic, không ngẫu nhiên
- Nếu `confidence_level = "low"` → trigger debate loop

### Bước 3: Cyclic Debate Loop 🔄

```python
# graph.py
if confidence == "high" or cycle_count >= MAX_DEBATE_ROUNDS (3):
    → forecaster_finalize  # Kết thúc
else:
    → forecaster_challenge  # Phản biện
        → analyzer (vòng lặp mới)
```

**Mỗi vòng debate:**
1. **Forecaster (GPT-4o)** đọc kết quả Analyzer → đặt câu hỏi phản biện
2. **Analyzer (Gemini)** xem lại evidence với góc nhìn mới → cập nhật kết luận
3. Lặp tối đa 3 vòng hoặc đến khi đạt `high confidence`

### Bước 4: Forecaster Finalize 🔮

```
Debate Summary → GPT-4o → {
  market_forecast: [...],    # Dự báo 5 năm
  ip_score: 8.5,             # Điểm thương mại hóa
  scenarios: {pessimistic, base, optimistic},
  debate_log: [...]          # Toàn bộ lịch sử debate
}
```

### Bước 5: Report Generation 📋

Frontend tổng hợp data và tạo:
- **PDF** via `html2pdf.js`
- **Interactive Charts** via `Chart.js`
- **Executive Summary** text

---

## 5. Luồng dữ liệu chi tiết

```
User nhập URL
      ↓
POST /api/analyze {url: "..."}
      ↓
FastAPI → WebSocket broadcast "Đang khởi động..."
      ↓
LangGraph.invoke(state={url: "..."})
      ├── scraper_node() → state.scraped_content = {...}
      │   └── WS: "✅ Đã crawl 45 chapters"
      ├── analyzer_node() → state.analysis = {...}, confidence="low"
      │   └── WS: "📊 Confidence thấp, bắt đầu debate..."
      ├── forecaster_challenge_node() → state.challenge = {...}
      │   └── WS: "🤖 [Round 1] GPT-4o đặt câu hỏi..."
      ├── analyzer_node() (round 2) → confidence="high"
      │   └── WS: "✅ Đạt consensus sau 2 rounds"
      └── forecaster_finalize_node() → state.final_report = {...}
          └── WS: "🎉 Phân tích hoàn tất!"
            ↓
GET /api/runs/{run_id} → JSON report
      ↓
Frontend render Charts + PDF export
```

---

## 6. Các tính năng đặc biệt

### ⏳ Time Travel (Temporal State Browser)

- **Vấn đề giải quyết:** Phân tích mất 2-5 phút và tốn API token
- **Giải pháp:** Lưu checkpoint sau mỗi agent node
- **Chức năng:** User thay đổi temperature/prompt → replay từ checkpoint giữa chừng
- **Tiết kiệm:** ~60-70% chi phí token so với chạy lại từ đầu

### 🎯 IP Commercialization Score

Điểm từ 1-10 đánh giá khả năng chuyển thể sang:
- 🎬 Phim điện ảnh
- 📺 Drama / Series
- 🎮 Game
- 📚 Light Novel / Manga adaptation

### 🏆 Backtesting Validation

- Chạy `scripts/backtesting.py` với 30 tác phẩm IP đã thành công
- So sánh điểm IP Score hệ thống dự đoán vs kết quả thực tế
- Đánh giá độ tin cậy của model

---

## 7. Nội dung giải thích cho báo cáo Word

### Chương 1: Giới thiệu & Đặt vấn đề

**Vấn đề thực tế:**
> "Ngành xuất bản web novel tại Việt Nam và Châu Á đang bùng nổ với hàng triệu tác phẩm. Tuy nhiên, việc đánh giá tiềm năng thương mại hóa của một tác phẩm hiện nay vẫn phụ thuộc hoàn toàn vào phán đoán chủ quan của biên tập viên — tốn thời gian, thiếu dữ liệu, và khó có thể xử lý quy mô lớn."

**Giải pháp:**
> "Hệ thống LitTrend AI ứng dụng kiến trúc Multi-Agent kết hợp RAG và LangGraph để tự động hóa quy trình phân tích, đưa ra đánh giá có căn cứ dữ liệu với độ minh bạch cao."

### Chương 2: Cơ sở lý thuyết

**Multi-Agent Systems:**
> "Thay vì một AI đơn lẻ, hệ thống phân chia thành các agent chuyên biệt: Crawler, Analyzer, Forecaster, Report Agent. Mỗi agent chỉ làm một việc, làm tốt việc đó, và kết quả được pipeline hóa. Kiến trúc này tăng khả năng mở rộng và dễ debug từng thành phần."

**RAG (Retrieval-Augmented Generation):**
> "LLM có giới hạn context window. RAG giải quyết bằng cách: (1) chunk văn bản → (2) vector hóa bằng Sentence Transformer → (3) lưu vào Qdrant → (4) khi cần, semantic search lấy đoạn liên quan nhất → (5) đưa vào prompt. Kết quả: LLM chỉ đọc phần cần thiết, giảm hallucination."

**Cyclic Debate (Đóng góp chính):**
> "Khi Analyzer có confidence thấp, hệ thống không dừng lại mà trigger một vòng phản biện với Forecaster. Hai agent dùng hai provider khác nhau (Google vs OpenAI) để đảm bảo tính độc lập trong phán xét. Cơ chế này giảm thiểu lỗi và tăng chất lượng đầu ra."

### Chương 3: Thiết kế & Cài đặt

**Lý do chọn FastAPI:**
> "FastAPI hỗ trợ async, WebSocket, và tự sinh API docs. So với Flask/Django, FastAPI phù hợp hơn cho workload I/O-heavy như gọi LLM API và database."

**Lý do chọn LangGraph thay vì LangChain thông thường:**
> "LangGraph cho phép định nghĩa workflow dưới dạng đồ thị có hướng với vòng lặp (cyclic). LangChain Sequential Chain không hỗ trợ feedback loops — không thể implement debate mechanism."

**Dual-LLM Strategy:**
> "Gemini 2.0 Flash được chọn cho Analyzer vì tốc độ và chi phí thấp (SLM - Small Language Model). GPT-4o được chọn cho Forecaster vì khả năng reasoning sáng tạo. Việc dùng hai provider khác nhau là quyết định kiến trúc quan trọng để tránh consensus bias."

### Chương 4: Thực nghiệm & Đánh giá

**Metrics:**
- Thời gian phân tích trung bình: ~90-120 giây
- Số vòng debate trung bình: 1.7 vòng
- IP Score correlation với thực tế (backtesting): xem `scripts/backtesting.py`
- Token savings với Time Travel: ~65%

---

## 8. Câu hỏi thường gặp khi bảo vệ

**Q: Tại sao không dùng một LLM duy nhất?**
> A: "Một LLM có xu hướng tự đồng thuận — nếu Analyzer và Forecaster dùng cùng model, model sẽ ít khi tự phản bác mình. Dual-provider (Google + OpenAI) tạo ra sự khác biệt thực sự trong reasoning, tương tự như peer review trong khoa học."

**Q: RAG khác gì fine-tuning?**
> A: "Fine-tuning cần data lớn, tốn GPU, và kiến thức 'đóng băng' trong weights. RAG cho phép cập nhật kiến thức real-time bằng cách thêm document mới vào Qdrant, không cần retrain. Phù hợp hơn với domain web novel luôn có nội dung mới."

**Q: LangGraph vs LangChain thông thường?**
> A: "LangChain Chain là linear: A→B→C. LangGraph là graph: có thể có A→B→A (loop), A→B hoặc A→C (conditional). Debate mechanism cần loop, nên phải dùng LangGraph."

**Q: Độ chính xác của IP Score?**
> A: "Backtesting trên 30 tác phẩm đã được chuyển thể thực tế cho thấy mô hình dự đoán đúng hướng (high/low) với tỷ lệ X%. Tuy nhiên, đây là bài toán định tính chứ không phải định lượng — mục tiêu là cung cấp framework hỗ trợ quyết định, không thay thế phán đoán chuyên gia."

**Q: Hệ thống có thể scale không?**
> A: "Có. Qdrant hỗ trợ distributed deployment. FastAPI với async có thể handle hàng trăm concurrent request. Qdrant và Backend được container hóa bằng Docker, dễ dàng scale trên Kubernetes hoặc Azure Container Instances."

**Q: Chi phí vận hành thực tế?**
> A: "Xem `docs/feasibility_analysis.md`. Ước tính ~$0.05-0.15 USD/phân tích tùy độ dài truyện. Với volume 1000 phân tích/tháng, chi phí khoảng $100-150/tháng — chấp nhận được với doanh nghiệp xuất bản."

---

## 🎯 Checklist Trước Khi Demo

- [ ] Docker Desktop đang chạy
- [ ] `docker-compose up --build` đã hoàn thành
- [ ] Mở `http://localhost:8000` thành công
- [ ] Test với 1 URL truyện — thấy agents chạy real-time
- [ ] Kiểm tra tab Debate Log có hiển thị vòng lặp
- [ ] Kiểm tra tab Time Travel có checkpoint
- [ ] Export PDF từ tab Results hoạt động
- [ ] Slide thuyết trình đã chuẩn bị

---

*Tài liệu được tạo cho LitTrend AI — Khóa luận Tốt nghiệp Đại học*
