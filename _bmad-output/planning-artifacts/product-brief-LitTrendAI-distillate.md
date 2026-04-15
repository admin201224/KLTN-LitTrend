---
title: "Product Brief Distillate: LitTrend AI"
type: "llm-distillate"
source: "product-brief-LitTrendAI.md"
created: "2026-04-08T15:15:00"
purpose: "Token-efficient context for downstream PRD creation"
---

# LitTrend AI - Detail Pack

## Academic & Strategic Context
- **Primary Goal:** Academic defense (Khóa Luận Tốt Nghiệp) with high scores, posing as a B2B SaaS product for Publisher IP Buyers.
- **Key Defensive Angle:** Prove the necessity of Multi-Agent over single LLM Prompts (solving token limits, reasoning degradation).
- **Presentation Strategy:** Focus on making complex backend processes (Agents debating) visible and understandable to professors via a polished UI.

## Technical Requirements Hints
- **Cyclic Logic (Thảo luận chéo):** Agents must be able to debate and cross-check. The PRD needs to define a state machine (LangGraph) with a `max_retries` circuit breaker to prevent infinite loops and runaway API costs.
- **Time Travel (Cỗ máy thời gian):** Users must be able to step back to specific workflow states, tweak LLM parameters (e.g., temperature, context window), and rerun specific nodes without reprocessing the entire dataset.
- **Model Tiering:** Needs structured routing. Use small, cheap models (e.g., Llama-3-8B) for Data Scraping & Extraction. Use Frontier Models (e.g., Claude 3.5 Sonnet) for final synthesis and economic forecasting.
- **Advanced RAG:** Qdrant Vector DB is the core. PRD should note the requirement for "Semantic Chunking" instead of blind character-count chunking.

## UI/UX Considerations (From Approved Screenshots)
- **Theme:** Premium, dark-mode styling with glassmorphism and vibrant accent colors (Cyan, Purple, Gradient Blues).
- **Core Dashboard Components Built/Required:**
  - Sentiment Radar Chart (Hào hứng, Hài lòng, Thất vọng, v.v.).
  - Genre Trend Timeline Line Chart (T1/25 -> T12/25).
  - Market Forecast Chart (Dự báo Hệ Thống 6 tháng tiếp theo - Lạc quan, Cơ sở, Bi quan).
  - YoY Growth Diverging Bar Chart (Tốc độ Tăng trưởng).
  - IP Scoring Leaderboard (Thương mại hóa - Top Ranking novels).
  - Executive Summary Cards (Phát hiện chính, Khuyến nghị chiến lược).
- **Critical MVP Additions:** 
  - Connection Status Badge: "Qdrant: Connected" is explicitly shown to demonstrate the RAG architecture is live.
  - *Must Have For MVP:* A "Run Analysis" (Chạy Phân Tích) flow that demonstrates the "Cyclic Logic" happening in real-time (e.g., a modal showing agent logs chatting with each other).

## Deferred / Out of Scope (Non-MVP)
- **Continuous Global Scraping:** Automatically parsing the entire internet 24/7 is too expensive and risky for a thesis. MVP will only fetch data when manually triggered on specific inputs.
- **Multi-modal Analysis:** Parsing TikTok/Douyin videos or audio for trends is out of scope. Text and platform metadata only.
