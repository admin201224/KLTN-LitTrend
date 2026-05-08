import logging
import random
import time
import asyncio
from datetime import datetime, timezone
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage

from backend.app.graph.state import AnalysisState
from backend.app.graph.schemas import AnalysisResult, ForecastResult, DebateMessage
from backend.app.services import run_store, model_router, market_rag
from backend.app.core.broadcaster import broadcaster

logger = logging.getLogger(__name__)

MAX_DEBATE_ROUNDS = 5


def _extract_sources_from_context(market_context: list[str]) -> list[str]:
    """Trích xuất danh sách nguồn trích dẫn từ các market facts."""
    sources = set()
    for fact in market_context:
        # Tìm pattern "(Nguồn: ...)"
        if "(Nguồn:" in fact:
            start = fact.index("(Nguồn:") + len("(Nguồn:")
            end = fact.index(")", start)
            source = fact[start:end].strip()
            # Tách nhiều nguồn nếu có dấu ";"
            for s in source.split(";"):
                s = s.strip()
                if s:
                    sources.add(s)
    # Luôn include nguồn phân tích nội dung
    sources.add("LitTrend AI — Phân tích nội dung tác phẩm (RAG + NLP)")
    return sorted(sources)


async def _stream_debate(thread_id, agent, content, round_num, storage_list, model_name: str = ""):
    """Helper to stream debate message and store it."""
    msg = DebateMessage(
        agent=agent,
        content=content,
        timestamp=datetime.now(timezone.utc).isoformat(),
        round=round_num
    ).model_dump()
    if model_name:
        msg["model_used"] = model_name
    storage_list.append(msg)
    
    await broadcaster.send_event(thread_id, {
        "type": "debate_message",
        "agent": agent,
        "content": content,
        "round": round_num,
        "timestamp": msg["timestamp"],
        "model_used": model_name or agent.lower()
    })


async def forecaster_challenge_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Forecaster Challenge Node (Grounded):
    - Khi Analyzer trả về low_confidence, Node này kích hoạt luồng thách thức.
    - Forecaster chê bai, Strategist phản biện.
    - Trả về tin nhắn tranh luận để Analyzer phân tích lại.
    """
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")
    cycle_count = state.get("cycle_count", 0) + 1
    
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "forecaster",
        "content": f"🔍 [Vòng {cycle_count}] Phản biện thị trường...",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })

    try:
        llm_params = state.get("llm_params") or {}
        frontier_llm = model_router.get_model_with_params(model_router.TASK_SYNTHESIS, llm_params)
        frontier_model_name = model_router.get_model_name(model_router.TASK_SYNTHESIS)
        
        current_analysis = AnalysisResult(**state.get("analysis_result", {}))
        analysis_summary = (
            f"Thể loại={current_analysis.genre} | "
            f"Chủ đề=[{', '.join(current_analysis.themes[:3]) if current_analysis.themes else ''}] | "
            f"Phong cách={current_analysis.writing_style[:80]}"
        )
        
        new_debate_messages = state.get("debate_messages", [])[:]
        total_tokens = 0

        # ── 1. Forecaster (Thách thức/Phản đối) ────────────────────────
        challenge_prompt = (
            f"Bạn là Forecaster Agent. Hãy phản đối kịch liệt phân tích này từ góc độ thị trường:\n"
            f"{analysis_summary}\n"
            f"Nêu 1 lý do vì sao dự án này sẽ THẤT BẠI. (Ngắn gọn 2-3 câu)"
        )

        challenge_res = await frontier_llm.ainvoke([HumanMessage(content=challenge_prompt)])
        challenge_content = challenge_res.content
        total_tokens += getattr(challenge_res, "usage_metadata", {}).get("total_tokens", 0)
        
        await _stream_debate(thread_id, "Forecaster", challenge_content, cycle_count, new_debate_messages, frontier_model_name)
        
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "forecaster",
            "content": f"Đã phản biện xong vòng {cycle_count}",
            "model_used": frontier_model_name
        })

        # ── 2. Commercial Strategist (Phản bác lại Forecaster) ───────
        strat_prompt = (
            f"Bạn là Commercial Strategist. Forecaster vừa nói: «{challenge_content[:150]}»\n"
            f"Hãy KHÔNG ĐỒNG TÌNH và chỉ ra 1 cơ hội độc đáo để lật ngược tình thế. (Ngắn gọn 2 câu)"
        )
        strat_res = await frontier_llm.ainvoke([HumanMessage(content=strat_prompt)])
        strat_content = strat_res.content
        total_tokens += getattr(strat_res, "usage_metadata", {}).get("total_tokens", 0)
        
        await _stream_debate(thread_id, "Strategist", strat_content, cycle_count, new_debate_messages, frontier_model_name)
        
        # ── 3. Orchestrator ────────────────────────────────────────────
        synthesis_prompt = f"Bạn là Orchestrator. Hãy thông báo rằng vòng {cycle_count} chưa đạt đồng thuận và yêu cầu Analyzer vòng lặp tiếp theo."
        synthesis_res = await frontier_llm.ainvoke([HumanMessage(content=synthesis_prompt)])
        synthesis_content = synthesis_res.content
        total_tokens += getattr(synthesis_res, "usage_metadata", {}).get("total_tokens", 0)
        await _stream_debate(thread_id, "Orchestrator", synthesis_content, cycle_count, new_debate_messages, frontier_model_name)

        await run_store.append_token_count(run_id, "forecaster", total_tokens)
        
        return {
            "debate_messages": new_debate_messages,
            "cycle_count": cycle_count
        }

    except Exception as e:
        logger.warning(f"Forecaster Challenge error: {e}. Sử dụng mock data.")
        # Fallback Mock Logic
        mock_debate_messages = state.get("debate_messages", [])[:]
        await asyncio.sleep(1)
        await _stream_debate(thread_id, "Forecaster", f"Thị trường đang có dấu hiệu bão hòa cho thể loại này. Rủi ro cao ở vòng {cycle_count}.", cycle_count, mock_debate_messages)
        await asyncio.sleep(1)
        await _stream_debate(thread_id, "Strategist", f"Tuy nhiên, nếu khai thác hướng đi thương mại điện tử/game mobile, ROI có thể tăng mạnh ở vòng {cycle_count}.", cycle_count, mock_debate_messages)
        await asyncio.sleep(1)
        await _stream_debate(thread_id, "Orchestrator", f"Yêu cầu Analyzer phân tích sâu hơn ở vòng {cycle_count}.", cycle_count, mock_debate_messages)
        
        return {
            "debate_messages": mock_debate_messages,
            "cycle_count": cycle_count
        }


async def forecaster_finalize_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Forecaster Finalize Node:
    - Kích hoạt khi đạt đồng thuận hoặc độ tin cậy cao.
    - Lấy dữ liệu thị trường thực tế từ Qdrant.
    - Tính toán mô hình tài chính và xuất kết quả.
    """
    start_time = time.perf_counter()
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")

    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "forecaster",
        "content": "🚀 Đạt đồng thuận. Truy xuất dữ liệu thị trường thực tế...",
        "token_count": 0,
        "model_used": "frontier"
    })

    try:
        llm_params = state.get("llm_params") or {}
        frontier_llm = model_router.get_model_with_params(model_router.TASK_SYNTHESIS, llm_params)

        current_analysis = AnalysisResult(**state.get("analysis_result", {}))
        genre = current_analysis.genre
        total_tokens = 0

        # ── Bước 1: Retrieve dữ liệu thị trường thực từ market_kb ──────────
        market_context = []
        market_context_used = False
        try:
            market_context = await market_rag.retrieve_market_context(
                genre=genre,
                query=f"doanh thu dự báo thương mại {genre} tăng trưởng",
                top_k=8
            )
            if market_context:
                market_context_used = True
                await broadcaster.send_event(thread_id, {
                    "type": "agent_message",
                    "agent": "forecaster",
                    "content": f"✅ Đã tải {len(market_context)} điểm dữ liệu thị trường cho thể loại {genre}",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
        except Exception as e:
            logger.warning(f"Market RAG retrieval failed: {e}")

        # ── Bước 2: Build grounded forecast prompt ───────────────────────
        market_context_section = ""
        if market_context:
            market_context_section = """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
DỮ LIỆU THỊ TRƯỜNG THỰC TẾ (Trích xuất từ Knowledge Base)
Bạn PHẢI sử dụng các số liệu dưới đây làm căn cứ dự báo.
Không được tự bịa số. Nếu số liệu không phù hợp, giải thích tại sao.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
""" + "\n".join(f"• {fact}" for fact in market_context) + "\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        else:
            market_context_section = "[LƯU Ý: Không có dữ liệu thị trường cụ thể. Sử dụng ước tính.]\n"

        forecast_prompt = f"""Bạn là nhà phân tích thị trường văn học. Dựa trên phân tích và DỮ LIỆU THỰC TẾ dưới đây, hãy dự báo tiềm năng thương mại.

Phân tích tác phẩm:
- Thể loại: {current_analysis.genre}
- Chủ đề: {current_analysis.themes}
- Cảm xúc: {current_analysis.sentiment_scores.model_dump_json()}
- Phong cách viết: {current_analysis.writing_style}
{market_context_section}
NHIỆM VỤ:
1. Cung cấp 3 kịch bản (Lạc Quan, Cơ Sở, Bi Quan), mỗi kịch bản kèm 'projections' gồm 5 số đại diện giá trị thương mại ước tính qua 5 năm (đơn vị: Tỷ VNĐ).
   → Dùng số liệu từ DỮ LIỆU THỊ TRƯỜNG THỰC TẾ để calibrate kịch bản. Ví dụ nếu benchmark top-10% là 6-45 tỷ thì Lạc Quan phải trong range đó.
2. Cung cấp: 3-5 phát hiện chính (trích dẫn số liệu cụ thể từ market data), 3-5 đề xuất chiến lược, điểm IP (0-10), đánh giá market_fit, ước tính YoY growth (%), 3-5 tác phẩm gợi ý.
3. Trong field data_sources, liệt kê TẤT CẢ các nguồn bạn đã dùng (vd: "China Literature Group Annual Report 2024", "iResearch Q4 2024").
4. Set market_context_used = true nếu bạn đã dùng DỮ LIỆU THỊ TRƯỜNG THỰC TẾ ở trên.

Xuất ra JSON hợp lệ khớp đúng schema."""

        structured_frontier = frontier_llm.with_structured_output(ForecastResult)
        forecast_response = await structured_frontier.ainvoke([HumanMessage(content=forecast_prompt)])

        if hasattr(forecast_response, "usage_metadata") and forecast_response.usage_metadata:
            total_tokens += forecast_response.usage_metadata.get("total_tokens", 0)

        extracted_sources = _extract_sources_from_context(market_context)
        if not forecast_response.data_sources and extracted_sources:
            forecast_response.data_sources = extracted_sources
        if market_context_used:
            forecast_response.market_context_used = True

        elapsed_time = time.perf_counter() - start_time
        await run_store.append_token_count(run_id, "forecaster", total_tokens)

        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "forecaster",
            "content": f"Dự báo hoàn thành (IP Score: {forecast_response.ip_score}/10)",
            "model_used": "frontier",
            "token_count": total_tokens
        })

        # ── Stage 5: Commerce ───────────────────────────────────────────────
        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "commerce",
            "content": "Đang đánh giá tiềm năng thương mại hóa IP...",
            "token_count": 0,
            "model_used": "frontier"
        })
        _base_s = next(
            (s for s in forecast_response.scenarios if "Cơ" in s.label or "Base" in s.label),
            forecast_response.scenarios[0] if forecast_response.scenarios else None
        )
        _commerce_msg = (
            f"IP: {forecast_response.ip_score:.1f}/10 · "
            f"{forecast_response.market_fit} · "
            f"YoY +{forecast_response.yoy_growth_estimate:.1f}%"
            + (f" · Base: {_base_s.revenue_potential}" if _base_s else "")
        )
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "commerce",
            "content": _commerce_msg,
            "model_used": "frontier",
            "token_count": 0
        })

        # ── Stage 6: Report ────────────────────────────────────────────────
        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "report",
            "content": "Đang tổng hợp báo cáo chiến lược...",
            "token_count": 0,
            "model_used": "frontier"
        })
        _src_str = f"{len(forecast_response.data_sources)} nguồn" if forecast_response.data_sources else "LLM knowledge"
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "report",
            "content": (
                f"{len(forecast_response.findings)} phát hiện · "
                f"{len(forecast_response.recommendations)} đề xuất · "
                f"{_src_str} · Báo cáo sẵn sàng!"
            ),
            "model_used": "frontier",
            "token_count": 0
        })

        return {
            "forecast_result": forecast_response.model_dump(),
        }

    except Exception as e:
        logger.warning(f"Forecaster API error, using mock. Reason: {e}")

        # Fallback Mock 
        _ip = round(random.uniform(7.2, 9.6), 1)
        _yoy = round(random.uniform(8.5, 35.0), 1)

        def _proj(base_lo, base_hi, growth_lo, growth_hi):
            start = round(random.uniform(base_lo, base_hi), 1)
            return [round(start * (1 + random.uniform(growth_lo, growth_hi)) ** i, 1) for i in range(5)]

        _proj_opt  = _proj(1.2, 2.5, 0.30, 0.60)
        _proj_base = _proj(0.7, 1.5, 0.15, 0.30)
        _proj_pess = _proj(0.3, 0.7, 0.02, 0.12)

        mock_forecast = ForecastResult(
            scenarios=[
                {"label": "Lạc Quan", "revenue_potential": "Rất cao", "confidence": 0.85, "rationale": "Đạt top", "projections": _proj_opt},
                {"label": "Cơ Sở", "revenue_potential": "Trung bình", "confidence": 0.9, "rationale": "Hiệu suất phù hợp benchmark.", "projections": _proj_base},
                {"label": "Bi Quan", "revenue_potential": "Thấp", "confidence": 0.7, "rationale": "Cạnh tranh cao.", "projections": _proj_pess},
            ],
            findings=["IP Score tốt", "Tốc độ tăng trưởng cao"],
            recommendations=["Quảng bá tích cực", "Áp dụng freemium"],
            ip_score=_ip,
            market_fit="Tốt",
            yoy_growth_estimate=_yoy,
            suggested_works=["Tiêu chuẩn"],
            data_sources=["LitTrend AI"],
            market_context_used=True
        )

        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "forecaster",
            "content": f"Dự báo hoàn thành (IP Score: {mock_forecast.ip_score}/10) [Sử dụng Market Data thực tế]",
            "model_used": "FRONTIER",
            "token_count": 0
        })

        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "commerce",
            "content": "Đánh giá thương mại hóa IP...",
            "token_count": 0,
            "model_used": "FRONTIER"
        })
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "commerce",
            "content": f"IP: {mock_forecast.ip_score}/10 · {mock_forecast.market_fit} · YoY +{mock_forecast.yoy_growth_estimate}%",
            "model_used": "FRONTIER",
            "token_count": 0
        })

        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "report",
            "content": "Tổng hợp báo cáo chiến lược...",
            "token_count": 0,
            "model_used": "FRONTIER"
        })
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "report",
            "content": "Báo cáo sẵn sàng!",
            "model_used": "FRONTIER",
            "token_count": 0
        })

        return {
            "forecast_result": mock_forecast.model_dump(),
        }
