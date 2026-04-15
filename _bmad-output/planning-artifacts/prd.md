---
stepsCompleted: ['step-01-init', 'step-02-discovery', 'step-02b-vision', 'step-02c-executive-summary', 'step-03-success', 'step-04-journeys', 'step-05-domain']
inputDocuments: 
  - 'c:\Users\ACER\Documents\KLTN\_bmad-output\planning-artifacts\research\technical-multi-agent-literature-trend-analyzer-research-2026-04-07.md'
  - 'c:\Users\ACER\Documents\KLTN\_bmad-output\brainstorming\brainstorming-session-2026-04-07-13-48.md'
documentCounts:
  briefCount: 0
  researchCount: 1
  brainstormingCount: 1
  projectDocsCount: 0
workflowType: 'prd'
classification:
  projectType: 'web_app'
  domain: 'scientific'
  complexity: 'medium'
  projectContext: 'greenfield'
---

# Product Requirements Document - KLTN

**Author:** Linh
**Date:** 2026-04-08

## Executive Summary

LitTrend AI is an AI-powered multi-agent analysis platform purpose-built for IP acquisition decision support in the web literature industry. The system ingests raw novel links or text files and produces structured commercial potential assessments — transforming a process that takes human editors days into a matter of minutes, with objective, hallucination-resistant outputs.

The platform targets **IP Acquisition Managers** at publishing houses, film studios, and IP trading companies who must evaluate potentially thousands of web novel candidates without being able to manually read them. The core mechanism is a coordinated swarm of specialized AI agents (Scraper, Literary Analyzer, Economic Forecaster) orchestrated via a stateful LangGraph graph, communicating asynchronously through a shared Qdrant vector memory — a "Smart Editorial Board" that eliminates single-LLM context-limit and reasoning degradation failures endemic to naive GenAI approaches.

The secondary audience is the **Academic Evaluation Committee** (Hội đồng Giảng viên) — the system is architecturally designed to be fully transparent and demonstrable, with live agent logs and LangSmith tracing visible through the dashboard interface.

### What Makes This Special

Three differentiators separate LitTrend AI from existing point-solution LLM tools:

1. **Cyclic Logic (Cross-Agent Debate):** Agents actively challenge each other's outputs via LangGraph's stateful graph cycles with hard-coded `max_retries` circuit breakers. The system produces consensus assessments rather than single-model opinions, structurally eliminating hallucination drift.

2. **Time-Travel Workflow (Stateful Replay):** Users can rewind to any node in the processing graph, adjust parameters (temperature, context window, model selection), and rerun only downstream nodes — without reprocessing ingested data. This is technically unique among thesis-level implementations and commercially relevant for analyst workflows.

3. **Model Tiering & Token Budget Control:** A structured routing layer assigns Small Language Models (e.g., Llama-3-8B) to deterministic extraction tasks and reserves Frontier Models (e.g., Claude 3.5 Sonnet) only for high-value synthesis and forecasting. This directly solves the primary production cost challenge of multi-agent AI systems.

## Project Classification

- **Project Type:** Web Application (Full-Stack: Python Backend + Modern Dashboard Frontend)
- **Domain:** Scientific / Academic — AI Systems Research applied to Publishing & IP Markets
- **Complexity:** Medium-High (Multi-agent orchestration + RAG infrastructure + real-time UI)
- **Project Context:** Greenfield — new system built from scratch
- **Strategic Context:** Dual-purpose: Academic Thesis Defense (primary) + B2B SaaS MVP (secondary)

## Success Criteria

### User Success
- **Efficiency:** IP Acquisition Managers can ingest and analyze a 50,000-word novel in under 5 minutes (down from days of manual reading).
- **Decision Confidence:** Identification of breakout potential points through the **Market Forecast Chart** before public trending occurs.
- **Comprehensive Visualization:** Users capture the "essence" of an IP at a glance via the full 5-chart dashboard suite (Radar, Timeline, Forecast, Bar, Leaderboard).
- **Transparency:** Users can audit the AI's reasoning via real-time agent "debate" logs shown in the analysis modal.

### Business & Academic Success
- **Academic Scorecard:** Successful demonstration of "Cyclic Logic" (Agent debate) and "Time Travel" (Stateful replay) to the committee, earning a top-tier grade.
- **Commercial Viability:** Proving a balanced token budget (Model Tiering) that reduces inference costs by > 60% compared to using frontier models for all tasks.
- **Infrastructure Integrity:** 100% connectivity reliability with Qdrant Vector DB, explicitly shown via the "Connected" live badge.

### Technical Success
- **Hallucination Mitigation:** 0% infinite loops in agent debate cycles due to hard-coded `max_retries` circuit breakers.
- **System Traceability:** Full integration with LangSmith for 100% observability of agent-to-agent communication paths.
- **Stateful Replay Performance:** Ability to rewind and rerun specific nodes in the LangGraph without data corruption or redundant ingestion calls.

### Measurable Outcomes
- **Runtime:** < 300 seconds for a full 50k word analysis pipeline from input to report.
- **Visualization Suite:** Dashboard accurately renders:
  1. **Sentiment Radar Chart** (Emotional spectrum mapping).
  2. **Genre Trend Timeline** (Historical and projected monthly trends).
  3. **Market Forecast Chart** (6-month commercial projections: Optimistic/Base/Pessimistic).
  4. **YoY Growth Bar Chart** (Year-over-year performance growth metrics).
  5. **IP Scoring Leaderboard** (Benchmarking input IP against existing high-performing catalogs).
- **Live Logging:** Real-time visibility of multi-agent debate logs in the "Run Analysis" modal.

## Product Scope

### MVP - Minimum Viable Product
- **Interface (Modern Dashboard):**
  - Dark-mode UI with glassmorphism and premium accent colors.
  - Interactive "Run Analysis" modal with live agent interaction logs (saved to history tab post-run).
  - "Qdrant: Connected" live status badge.
  - Executive Summary Cards (Findings & Strategic Recommendations).
- **Core Engine:**
  - 3-agent swarm (Scraper, Analyzer, Forecaster) orchestrated via LangGraph.
  - Cyclic Logic mechanism for cross-agent debate.
  - Model Tiering architecture (SLM for extraction, Frontier LLM for synthesis).
- **Output:**
  - Automated generation of the 5-chart analysis suite.
  - Exportable summary reports (PDF/CSV).

### Growth Features (Post-MVP)
- **Continuous Monitoring:** Scheduled scraping of platform leaderboards to flag trending IPs automatically.
- **User Collaboration:** Shared workspaces for editorial teams to comment on and annotate AI generated reports.
- **Multi-modal Support:** Analyzing Douyin/TikTok trends (Video/Audio) to supplement text analysis.

### Vision (Future)
- **IP Trading Marketplace:** A direct connection platform between authors and publishers with AI-driven valuation.
- **Full Automation:** Automated summary writing and drafting of preliminary IP transfer agreements.

## User Journeys

### Journey 1: Cuộc thẩm định "vắt chân lên cổ" (Sarah - IP Acquisition Manager)
- **Nhân vật:** Sarah, chuyên viên thu mua IP tại một studio phim lớn.
- **Bối cảnh:** Sếp yêu cầu Sarah đánh giá một bộ truyện 1000 chương ngay trong sáng mai. Đọc thủ công là bất khả thi.
- **Hành động:** Sarah đăng nhập LitTrend AI, dán link truyện và nhấn "Chạy Phân Tích".
- **Khoảnh khắc giá trị:** Mặc dù không chờ xem live log, khi kết quả hoàn tất, biểu đồ **Market Forecast** dự báo một điểm bùng nổ cực mạnh. Tab **Debate History** ghi nhận rõ Agents đã tranh luận thế nào để ra quyết định đó.
- **Kết quả:** Sarah xuất file PDF báo cáo, tự tin đề xuất mua bản quyền nhanh với lập luận số liệu vững chắc.

### Journey 2: Buổi bảo vệ "không kẽ hở" (Prof. Nam - Hội đồng chấm KLTN)
- **Nhân vật:** GS. Nam, một người cực kỳ khắt khe với các dự án AI.
- **Bối cảnh:** Thầy nghi ngờ hệ thống của sinh viên chỉ là một "vỏ bọc" gọi ChatGPT đơn giản và dễ bị ảo giác.
- **Hành động:** Thầy yêu cầu giải trình tại sao AI kết luận bộ truyện này có tiềm năng.
- **Khoảnh khắc giá trị:** Sinh viên mở tab **Debate History**, thầy Nam tận mắt thấy Agent "Analyzer" đưa ra nhận định và bị "Forecaster" phản biện bằng dữ liệu thị trường (Cyclic Logic).
- **Kết quả:** Bị thuyết phục bởi kiến trúc bài bản và tính minh bạch, thầy Nam đánh giá đồ án đạt điểm tuyệt đối về năng lực kỹ thuật và tính thực tiễn.

### Journey 3: Người gác cổng ngân sách (Minh - Admin/DevOps)
- **Nhân vật:** Minh, kỹ sư quản lý vận hành nền tảng.
- **Bối cảnh:** Hệ thống mở rộng, số lượng truy vấn tăng cao, Minh cần quản trị chi phí API.
- **Hành động:** Truy cập Dashboard quản trị hệ thống nội bộ.
- **Khoảnh khắc giá trị:** Nhờ **Model Tiering**, hệ thống chứng minh 85% tác vụ (scraping, chunking) dùng SLM giá rẻ, khóa chi phí vận hành ở mức thấp và an toàn.
- **Kết quả:** Mức chi trả API lý tưởng, dự án duy trì được độ dài hơi mà không phá sản.

### Journey 4: Thí nghiệm "Cỗ máy thời gian" (Linh - Researcher)
- **Nhân vật:** Linh, sinh viên thực hiện kiểm chứng và nghiên cứu sự thay đổi kết quả Model.
- **Bối cảnh:** Linh muốn biết: "Nếu tham số bối cảnh thay đổi, kết quả xuất ra sao?" mà không muốn tốn kém cào lại data.
- **Hành động:** Linh dùng tính năng **Time Travel** khôi phục trạng thái từ Checkpoint của LangGraph, chỉ chạy lại "Forecaster".
- **Khoảnh khắc giá trị:** Biểu đồ vẽ lại rẽ nhánh từ một checkpoint cũ với cost token cận 0.
- **Kết quả:** Trải nghiệm nghiên cứu mượt mà, phản hồi ngay lập tức, tiết kiệm tài nguyên lớn.

### Journey Requirements Summary
- **Capability 1 (Analysis Execution):** Input link/text và kích hoạt chu trình pipeline các Agent.
- **Capability 2 (Asynchronous History):** Tạo và lưu Debate History dưới dạng UI phong cách "Chat bubble" giúp user kiểm chứng dễ dàng sau khi hoàn thành chạy.
- **Capability 3 (State Management):** Hệ thống Time Travel qua các Checkpoints của LangGraph để thay đổi tham số không cần làm lại từ đầu.
- **Capability 4 (Cost/Tiering Tracking):** Quản lý chi phí (có thể là admin view hoặc console log rõ) thể hiện vai trò Model Tiering.

## Domain-Specific Requirements

### Compliance & Regulatory
- **Bản quyền & Sử dụng dữ liệu công bằng (Fair Use):** Khi cào dữ liệu tác phẩm, hệ thống phải đảm bảo việc trích xuất (text extraction) tuân thủ luật bản quyền. Không xuất nguyên văn tác phẩm ra báo cáo, chỉ đưa ra các phân tích dẫn chứng nhỏ lẻ.
- **Quy chuẩn đánh giá khoa học (Peer Review Standards):** Thuật toán đánh giá độ chính xác của dự báo phải có tham chiếu cơ sở (Baseline benchmark). Việc "Chấm chéo tự động" thông qua LLM-as-a-judge cần mô phỏng được tiêu chuẩn review của chuyên gia.

### Technical Constraints
- **Validation Methodology (Phương pháp thẩm định):** Cần lưu lại mọi tham số của LLM (Temperature, Top_P, System Prompt Version) đối với mỗi lượt chạy phân tích để đảm bảo tính minh bạch học thuật.
- **Reproducibility (Tính có thể sao chép kết quả):** Tích hợp vào cơ chế "Time Travel". Khi mô hình chạy lại tại một node (checkpoint) nhất định với cùng tham số, hệ thống phải tái hiện được chuỗi tư duy hoặc có giới hạn độ lệch cho phép.
- **Computational Resources (Nguồn lực tính toán):** Token budget và RAG storage cap phải được kiểm soát chặt chẽ bằng Model Tiering để ngăn chặn chi trả quá mức cho API (budget blowout).

### Integration Requirements
- **Crawling Ethics:** Cơ chế cào dữ liệu bắt buộc tuân theo tệp `robots.txt` của các nền tảng xuất bản gốc để tránh hệ thống bị block IP. Cần giới hạn tỉ lệ rate limit khi request.

### Risk Mitigations
- **Ảo giác thuật toán (Algorithmic Hallucination Mitigation):** Buộc phải sử dụng cơ chế Cyclic (Vòng lặp) có gắn điểm giới hạn (circuit breaker / max_retries) để ngăn chặn 2 tác tử suy luận vòng tròn.
- **Data Poisoning Risk (Độc quyền dữ liệu Vector):** Làm sạch tệp mẫu đưa vào Qdrant để đảm bảo nền tảng RAG không bị truy xuất sai lệch do các document embedding rác.
��i nghiệm nghiên cứu mượt mà, phản hồi ngay lập tức, tiết kiệm tài nguyên lớn.

### Journey Requirements Summary
- **Capability 1 (Analysis Execution):** Input link/text và kích hoạt chu trình pipeline các Agent.
- **Capability 2 (Asynchronous History):** Tạo và lưu Debate History dưới dạng UI phong cách "Chat bubble" giúp user kiểm chứng dễ dàng sau khi hoàn thành chạy.
- **Capability 3 (State Management):** Hệ thống Time Travel qua các Checkpoints của LangGraph để thay đổi tham số không cần làm lại từ đầu.
- **Capability 4 (Cost/Tiering Tracking):** Quản lý chi phí (có thể là admin view hoặc console log rõ) thể hiện vai trò Model Tiering.

