# LitTrend AI — Multi-Agent Literary Intelligence System

## Giới thiệu Đồ án
**Tên đề tài:** Xây dựng hệ thống multi-agent phân tích xu hướng văn học mạng và dự báo thương mại hoá nội dung sáng tạo.

**LitTrend AI** là một hệ thống ứng dụng trí tuệ nhân tạo tiên tiến, sử dụng mô hình đa tác nhân (Multi-Agent Architecture) để tự động hóa quy trình phân tích và đánh giá tiềm năng thương mại của các tác phẩm văn học mạng (Web Novels). Hệ thống giúp giảm tải khối lượng công việc khổng lồ cho các Biên tập viên (BTV), cung cấp góc nhìn đa chiều dựa trên dữ liệu (data-driven) cho các nhà đẩu tư và nhà xuất bản.

## Các tính năng nổi bật (Dành cho Demo / Bảo vệ)
1.  **Kiến trúc Multi-Agent Orchestration:**
    *   Hệ thống gồm 6 Agents chuyên biệt: Crawler, Trend, Sentiment, Forecast, Commerce, Report.
    *   Các agent hoạt động theo một quy trình (pipeline) khép kín, chuyền ngữ cảnh cho nhau một cách thông minh.
2.  **RAG (Retrieval-Augmented Generation) với Qdrant:**
    *   Sử dụng CSDL Vector (Qdrant) để lưu trữ và truy xuất các đoạn trích (chunks) từ truyện. Điều này cho phép AI hiểu chính xác ngữ cảnh mà không bị giới hạn token.
3.  **Cyclic Debate (Tranh luận xoay vòng):**
    *   Cơ chế độc quyền: Nếu Agent phân tích (Analyzer) đưa ra kết quả không chắc chắn (low confidence), Agent dự báo (Forecaster) sẽ "thách thức" lại kết quả đó, ép Analyzer phải xem xét lại dữ liệu và đưa ra nhận định chính xác hơn.
4.  **Temporal State Browser (Time Travel):**
    *   Hệ thống lưu trữ từng trạng thái (checkpoints) của biểu đồ thực thi (LangGraph-style). Người dùng có thể quay lại một bước trước đó, thay đổi tham số (ví dụ: Temperature, Top-P) và chạy lại (Replay) từ điểm đó mà không cần cào (scrape) lại dữ liệu từ đầu.
5.  **Phát sinh Báo cáo Chuyên nghiệp:**
    *   Xuất báo cáo chi tiết trực tiếp ra HTML có thể in ấn (PDF) hoặc lưu dạng TXT/JSON cho các hệ thống khác. Điểm IP (IP Score) và 3 kịch bản dự báo doanh thu.

## Công nghệ sử dụng
*   **Trí tuệ Nhân tạo:** Google Gemini (1.5 Pro & 1.5 Flash), Sentence Transformers (all-MiniLM-L6-v2).
*   **Backend:** FastAPI (Python), LangGraph concepts.
*   **Vector Database:** Qdrant.
*   **Quản lý Package & Môi trường:** `uv`.
*   **Frontend:** Vanilla JS, Chart.js, HTML/CSS (Glassmorphism UI).

---

## Hướng dẫn Cài đặt & Chạy dự án (Local Development)

### 1. Yêu cầu hệ thống
*   Python 3.12+
*   Docker & Docker Compose (Dành cho Qdrant DB)
*   Công cụ quản lý gói `uv` (Cài đặt: `pip install uv`)

### 2. Thiết lập Môi trường
1. Clone dự án về máy.
2. Copy file `.env.example` thành `.env` và điền API keys của bạn:
   ```env
   OPENAI_API_KEY=your_key_here
   GOOGLE_API_KEY=your_key_here
   QDRANT_URL=http://localhost:6333
   ```
3. Cài đặt các thư viện phụ thuộc bằng `uv`:
   ```bash
   uv sync
   ```

### 3. Khởi chạy Hệ thống
Hệ thống cần 2 thành phần hoạt động song song: Database (Qdrant) và Backend Server.

**Bước 3.1. Chạy Qdrant bằng Docker**
Mở terminal và chạy:
```bash
docker-compose up -d qdrant
```

**Bước 3.2. Chạy Backend (FastAPI)**
Trong một terminal khác, bật môi trường ảo và chạy server:
```bash
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Hệ thống sẽ chạy tại `http://localhost:8000`. Giao diện Frontend được serve trực tiếp từ Backend.

## Cấu trúc Thư mục Chính
```
KLTN/
├── backend/
│   ├── app/
│   │   ├── agents/     # Core logic của các AI Agents (scraper, analyzer, forecaster)
│   │   ├── api/        # API Routes (history, checkpoints, analysis...)
│   │   ├── core/       # Cấu hình WebSocket, Config, WebSocket Broadcaster
│   │   ├── graph/      # Định nghĩa State và biểu đồ luồng chạy (Pipeline)
│   │   └── services/   # Tích hợp LLM Router, RAG (Qdrant), DB lưu trữ Runs
│   └── main.py         # Entry point của FastAPI
├── frontend/
│   ├── css/
│   ├── js/             # app.js (Tương tác UI & WS), api.js (Call Backend)
│   └── index.html      # Giao diện chính (Dashboard)
├── data/               # Các file DB SQLite lưu metadata của Runs
├── docker-compose.yml
├── pyproject.toml      # Dependency Configs
└── README.md
```

## Chịu trách nhiệm phát triển
*   Dự án dành cho Khóa luận Tốt nghiệp Đại học.
