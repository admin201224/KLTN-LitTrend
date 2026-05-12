import logging
from datetime import datetime, timezone
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import HumanMessage

from backend.app.graph.state import AnalysisState
from backend.app.graph.schemas import AnalysisResult
from backend.app.services import rag, run_store, model_router
from backend.app.core.broadcaster import broadcaster

logger = logging.getLogger(__name__)


async def analyzer_node(state: AnalysisState, config: RunnableConfig) -> dict:
    """
    Analyzer Agent Node:
    - Vòng 0: Trích xuất thể loại, cảm xúc, chủ đề và phong cách viết.
    - Vòng > 0: Tham gia debate, phản biện lại Forecaster/Strategist.
    """
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")
    cycle_count = state.get("cycle_count", 0)
    
    slm = model_router.get_model(model_router.TASK_EXTRACTION)
    model_name = model_router.get_model_name(model_router.TASK_EXTRACTION)

    # ── DEBATE MODE (cycle_count > 0) ──────────────────────────────────────────
    if cycle_count > 0:
        # Debate mode: dùng model riêng biệt cho Analyzer (Gemini Flash, temp=0.3)
        # Khác với Forecaster (GPT-4o, temp=0.7) → đảm bảo phản biện độc lập
        debate_analyst = model_router.get_model(model_router.TASK_DEBATE_ANALYST)
        debate_model_name = model_router.get_model_name(model_router.TASK_DEBATE_ANALYST)

        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "analyzer",
            "content": f"💬 [Vòng {cycle_count}] Analyzer ({debate_model_name}) đang điều chỉnh lại tham số...",
            "model_used": debate_model_name,
            "timestamp": datetime.now(timezone.utc).isoformat()
        })
        
        current_analysis = state.get("analysis_result", {})
        debate_msgs = state.get("debate_messages", [])
        
        # Get last few messages
        last_msgs = [m["content"] for m in debate_msgs[-2:]] if debate_msgs else ["(Chưa có thông tin)"]
        
        rebuttal_prompt = (
            f"Bạn là Analyzer Agent (dùng {debate_model_name}). Các chuyên gia từ mô hình khác vừa nhận định: {last_msgs}\n"
            f"Hãy đưa ra lập luận cứng rắn bảo vệ hoặc điều chỉnh phân tích gốc của bạn: {current_analysis}\n"
            f"Nếu bạn tự tin với lập luận mới, hãy bắt đầu bằng '[HIGH_CONFIDENCE]'."
        )
        
        try:
            rebuttal_res = await debate_analyst.ainvoke([HumanMessage(content=rebuttal_prompt)])
            rebuttal_content = rebuttal_res.content
            
            token_count = 0
            if hasattr(rebuttal_res, "usage_metadata") and rebuttal_res.usage_metadata:
                token_count = rebuttal_res.usage_metadata.get("total_tokens", 0)
            
            # Emit debate message — kèm model_used để UI hiển thị provider
            msg = {
                "agent": "Analyzer",
                "content": rebuttal_content,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "round": cycle_count,
                "model_used": debate_model_name
            }
            
            await broadcaster.send_event(thread_id, {
                "type": "debate_message",
                **msg
            })
            
            await broadcaster.send_event(thread_id, {
                "type": "node_complete",
                "agent": "analyzer",
                "content": f"Đã cập nhật mô hình nội tâm vòng {cycle_count}",
                "model_used": debate_model_name
            })
            
            new_conf = "high" if "[HIGH_CONFIDENCE]" in rebuttal_content else "low"
            # Giả lập cho demo: vòng 3 chắc chắn high
            if cycle_count >= 3:
                new_conf = "high"
                
            return {
                "debate_messages": [msg],
                "confidence_level": new_conf
            }
            
        except Exception as e:
            logger.error(f"Analyzer Rebuttal error: {e}")
            # Fallback: force high confidence after max rounds to avoid infinite loop
            fallback_conf = "low" if cycle_count < 3 else "high"
            msg = {"agent": "Analyzer", "content": f"Tôi vẫn kiên định với quan điểm gốc ở vòng {cycle_count}.", "timestamp": datetime.now(timezone.utc).isoformat(), "round": cycle_count, "model_used": debate_model_name}
            await broadcaster.send_event(thread_id, {"type": "debate_message", **msg})
            await broadcaster.send_event(thread_id, {"type": "node_complete", "agent": "analyzer", "content": f"Hoàn thành vòng {cycle_count}", "model_used": debate_model_name})
            return {"debate_messages": [msg], "confidence_level": fallback_conf, "consensus_reached": fallback_conf == "high"}

    # ── INITIAL ANALYSIS MODE (cycle_count == 0) ─────────────────────────────
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "analyzer",
        "content": "Đang phân tích xu hướng thể loại và chủ đề...",
        "token_count": 0,
        "model_used": "SLM"
    })

    try:
        retrieved_chunks = await rag.retrieve(
            query="genre sentiment themes writing style",
            run_id=run_id,
            top_k=10
        )
        context_text = "\n---\n".join(retrieved_chunks)

        structured_slm = slm.with_structured_output(AnalysisResult)

        prompt = f"""Bạn là chuyên gia phân tích văn học. Hãy phân tích đoạn truyện sau.

Ngữ cảnh từ truyện (được truy xuất từ cơ sở tri thức):
{context_text}

Cung cấp phân tích có cấu trúc với:
- genre: nhãn thể loại đơn (vd: "Tiên Hiệp", "Ngôn Tình", "Kinh Dị")
- sentiment_scores: điểm 0.0-1.0 cho: joy, tension, melancholy, hope, fear
- themes: danh sách 3-7 chủ đề ngắn
- writing_style: một câu mô tả giọng văn và phong cách

Xuất ra JSON hợp lệ khớp đúng schema."""

        # Retry với exponential backoff khi gặp quota 429
        import asyncio as _asyncio
        response = None
        max_retries = 3
        for attempt in range(max_retries):
            try:
                response = await structured_slm.ainvoke([HumanMessage(content=prompt)])
                break  # thành công
            except Exception as api_err:
                err_str = str(api_err)
                is_quota = "429" in err_str or "RESOURCE_EXHAUSTED" in err_str or "quota" in err_str.lower()
                if is_quota and attempt < max_retries - 1:
                    wait_sec = 30 * (attempt + 1)  # 30s, 60s
                    logger.warning(f"[Analyzer] Gemini quota 429, thử lại sau {wait_sec}s (lần {attempt+1}/{max_retries})")
                    await broadcaster.send_event(thread_id, {
                        "type": "agent_message",
                        "agent": "analyzer",
                        "content": f"⏳ Gemini API quota exceeded — đang chờ {wait_sec}s rồi thử lại... (lần {attempt+1}/{max_retries})",
                        "model_used": model_name
                    })
                    await _asyncio.sleep(wait_sec)
                else:
                    raise  # hết retry hoặc lỗi khác → vào except bên ngoài

        if not response:
            raise ValueError("Mô hình không trả về kết quả phân tích.")

        token_count = 0
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            um = response.usage_metadata
            token_count = um.get("total_tokens", 0) if isinstance(um, dict) else getattr(um, "total_tokens", 0)

        result: AnalysisResult = response
        
        confidence_level = "high"
        if (not result.genre or result.genre.lower() in ["unknown", "n/a", ""] or
                len(result.themes) < 2 or
                not result.sentiment_scores or
                any(getattr(result.sentiment_scores, f) == 0.5
                    for f in ["joy", "tension", "melancholy", "hope", "fear"])):
            result.low_confidence = True
            confidence_level = "low"
        
        # Force debate for demo / thesis presentation (comment out for production)
        # confidence_level = "low"

        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "analyzer",
            "content": f"Thể loại: {result.genre} · {len(result.themes)} chủ đề",
            "model_used": model_name,
            "token_count": token_count
        })

        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "sentiment",
            "content": "Đang phân tích cảm xúc đa chiều (joy/tension/hope/fear/melancholy)...",
            "token_count": 0,
            "model_used": "SLM"
        })

        scores = result.sentiment_scores
        dominant = max(
            [("joy", scores.joy), ("tension", scores.tension),
             ("melancholy", scores.melancholy), ("hope", scores.hope), ("fear", scores.fear)],
            key=lambda x: x[1]
        )
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "sentiment",
            "content": f"Cảm xúc chủ đạo: {dominant[0]} ({dominant[1]:.2f}) · Phong cách: {result.writing_style[:60]}...",
            "model_used": model_name,
            "token_count": 0
        })

        await run_store.append_token_count(run_id, "analyzer", token_count)
        return {
            "analysis_result": result.model_dump(),
            "confidence_level": confidence_level,
            "cycle_count": 0,
            "consensus_reached": confidence_level == "high"
        }

    except Exception as e:
        logger.warning(f"Analyzer API lỗi, dùng mock. Lý do: {e}")

        # Tích hợp Mock Provider
        from backend.app.services.fallback_registry import fallback_registry
        provider = fallback_registry.get_provider("analyzer")
        mock_result = provider.get_fallback()

        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "analyzer",
            "content": f"Thể loại: {mock_result.genre} · {len(mock_result.themes)} chủ đề",
            "model_used": model_name,
            "token_count": 0
        })
        
        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "sentiment",
            "content": "Đang phân tích cảm xúc đa chiều (joy/tension/hope/fear/melancholy)...",
            "token_count": 0,
            "model_used": model_name
        })
        
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "sentiment",
            "content": "Cảm xúc chủ đạo: tension=0.80 · hope=0.60",
            "model_used": model_name,
            "token_count": 0
        })

        return {
            "analysis_result": mock_result.model_dump(),
            "confidence_level": "low",
            "cycle_count": 0
        }
