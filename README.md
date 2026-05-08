# LitTrend AI — Multi-Agent Literary Trend Analysis & IP Commercialization Platform

> 🎓 **Khóa luận Tốt nghiệp Đại học** | Intelligent Web Novel Analysis System powered by AI Agents

**Tên đề tài (Tiếng Việt):** *"Xây dựng hệ thống multi-agent phân tích xu hướng văn học mạng và dự báo thương mại hoá nội dung sáng tạo"*

**Tên đề tài (Tiếng Anh):** *"Building a Multi-Agent System for Analyzing Web Literature Trends and Predicting Content Commercialization Potential"*

## 📌 Project Overview

**LitTrend AI** is an advanced AI-powered platform that uses Multi-Agent Architecture to automate the analysis and evaluation of commercial potential for web novels. The system reduces workload for editors, provides data-driven insights for investors and publishers, and helps creators understand market trends.

### 🎯 Key Use Cases
- **For Publishers**: Identify trending stories with high commercialization potential
- **For Investors**: Make data-driven decisions on IP acquisition and adaptation
- **For Creators**: Understand market demand and optimize content strategy
- **For Editors**: Streamline the tedious process of story evaluation

### 👥 Student Information
- **Sinh viên thực hiện:** Duy Linh
- **Loại đồ án:** Khóa luận Tốt nghiệp Đại học
- **Lĩnh vực:** Artificial Intelligence, Multi-Agent Systems, NLP

## 🌟 Core Features

### 1. 🤖 Multi-Agent Orchestration Architecture
The system consists of **6 specialized AI agents** working in a coordinated pipeline:

```
URL Input
   ↓
[🔍 Crawler Agent] → Scrape story metadata & chapters
   ↓
[📊 Trend Analyzer] + [💬 Sentiment Agent] → Analyze patterns & emotions
   ↓
[🔮 Forecaster] + [💰 Commerce Agent] → Predict trends & IP value
   ↓
[📋 Report Agent] → Generate professional insights
   ↓
Executive Summary + Data Visualizations
```

**Agent Details:**
- **🔍 Crawler**: Scrapes story chapters from TruyenFull, Wattpad, and other platforms
- **📊 Trend Analyzer**: Identifies genre trends, seasonal patterns, and market movements
- **💬 Sentiment Agent**: Analyzes reader emotions, review sentiment, community feedback
- **🔮 Forecaster**: Predicts future trend trajectories with 5-year horizon (ARIMA-LTS)
- **💰 Commerce Agent**: Calculates IP Commercialization Score (movie/drama/game potential)
- **📋 Report Agent**: Synthesizes all findings into executive summary with visualizations

### 2. 🧠 Retrieval-Augmented Generation (RAG) with Qdrant
- **Vector Database**: Qdrant for semantic search over story chunks
- **Embeddings**: Sentence Transformers (all-MiniLM-L6-v2) for contextualized understanding
- **Benefits**: Overcomes token limitations, provides precise context for AI analysis
- **Scalable**: Can handle millions of story chapters without performance degradation

### 3. 🎯 Cyclic Debate Mechanism (Unique Feature)
When confidence is low, agents "debate" to reach consensus:
1. **Analyzer** proposes initial analysis with confidence score
2. If confidence < threshold, **Forecaster** challenges the conclusion
3. **Analyzer** re-examines evidence with Forecaster's perspective
4. System reaches higher-confidence consensus or flags for manual review

**Benefits**: Reduces hallucinations, improves accuracy, provides audit trail

### 4. ⏳ Temporal State Browser (Time Travel)
- **Checkpoint System**: Every agent state saved using LangGraph-style persistence
- **Parameter Replay**: Change Temperature, Top-P, or Prompt version at any checkpoint
- **Cost Optimization**: Replay from middle point saves ~60-70% of tokens vs re-running
- **Audit Trail**: Full history of decisions with timestamps and metadata

### 5. 📊 Professional Report Generation
**Export Formats:**
- 📑 **PDF**: Print-ready with charts, tables, recommendations
- 📊 **JSON**: Machine-readable for downstream systems
- 📄 **TXT**: Simple text for archives

**Report Contents:**
- Executive Summary with key findings
- 5+ interactive charts (sentiment radar, market forecast, genre timeline)
- IP Commercialization Score (1-10 scale)
- 3 Revenue Scenarios (Pessimistic, Base, Optimistic)
- Similar Works Recommendation Table
- Data Quality Assessment

### 6. 🎨 Real-Time Visualization Dashboard
- **Agent Orchestra View**: Real-time progress visualization with WebSocket updates
- **5 Analysis Views**: Home, Analysis, Results, Debate Log, Time Travel
- **Responsive Design**: Works on desktop and mobile
- **Glassmorphism UI**: Modern cyan-to-purple gradient theme
- **Interactive Charts**: Chart.js with dynamic updates

## 🛠️ Tech Stack & Architecture

### Backend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI | Async REST API with WebSocket support |
| AI Models | Google Gemini (2.5 Pro & Flash) | LLM for analysis & generation |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) | Text vectorization for RAG |
| Agent Framework | LangGraph | Stateful multi-agent orchestration |
| Vector DB | Qdrant | Semantic search & RAG storage |
| Relational DB | SQLite (aiosqlite) | Runs history & metadata |
| Data Processing | BeautifulSoup4, lxml | Web scraping & parsing |
| Observability | LangSmith | Agent execution tracing |

### Frontend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | Vanilla JS | No build step, lightweight |
| UI Library | Chart.js | Interactive data visualizations |
| Export | html2pdf.js | Client-side PDF generation |
| Styling | CSS3 (Glassmorphism) | Modern gradient UI design |
| Communication | WebSocket | Real-time agent status updates |

### Infrastructure
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Package Manager | uv | Fast Python dependency management |
| Containerization | Docker | Production-ready deployment |
| Orchestration | Docker Compose | Multi-service coordination (dev/test) |
| Cloud Deployment | Azure Container Instances | Serverless container hosting |

### System Architecture Diagram
```
┌─────────────────────────────────────────────────────────────┐
│                        FRONTEND (Vanilla JS)                │
│          ├─ Home View (Market Overview)                     │
│          ├─ Analysis View (Input + Agent Orchestra)         │
│          ├─ Results View (Charts & Reports)                 │
│          ├─ Debate View (Cyclic Cross-Check Log)           │
│          └─ Time Travel View (Checkpoint Replay)            │
└──────────────────────────────────────────────────────────────┘
                              ↓ WebSocket & REST API
┌──────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI + LangGraph)             │
│  ┌─────────────────────────────────────────────────────────┐ │
│  │ Agent Pipeline (Orchestrated State Machine)             │ │
│  │ ┌─────────────────────────────────────────────────────┐ │ │
│  │ │ Crawler → Trend+Sentiment → Forecast+Commerce→Report│ │ │
│  │ └─────────────────────────────────────────────────────┘ │ │
│  │                    ↓ Cyclic Debate                      │ │
│  │              (If Low Confidence)                        │ │
│  └─────────────────────────────────────────────────────────┘ │
│                    ↓                    ↓                      │
│  ┌────────────────────┐    ┌────────────────────────────┐   │
│  │ Qdrant Vector DB   │    │ SQLite (Runs History)      │   │
│  │ - Story Embeddings │    │ - Analysis Results         │   │
│  │ - Market Knowledge │    │ - Checkpoints              │   │
│  │ - RAG Storage      │    │ - User Sessions            │   │
│  └────────────────────┘    └────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
                              ↓
              ┌────────────────────────────────┐
              │ External LLM Services          │
              │ - Google Gemini (Analysis)     │
              │ - OpenAI (Fallback)            │
              │ - LangSmith (Observability)    │
              └────────────────────────────────┘
```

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
