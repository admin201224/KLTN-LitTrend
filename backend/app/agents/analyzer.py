import logging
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
    Trích xuất thể loại, cảm xúc, chủ đề và phong cách viết từ các đoạn truyện.
    Emit events cho cả 2 sub-stage: Trend + Sentiment.
    Có fallback mock khi API hết quota.
    """
    thread_id = state.get("thread_id", "default")
    run_id = state.get("run_id")

    # ── Stage 1: Trend analysis ──────────────────────────────────────────────
    await broadcaster.send_event(thread_id, {
        "type": "node_start",
        "agent": "analyzer",
        "content": "Đang phân tích xu hướng thể loại và chủ đề...",
        "token_count": 0,
        "model_used": "SLM"
    })

    try:
        # Lấy context từ RAG
        retrieved_chunks = await rag.retrieve(
            query="genre sentiment themes writing style",
            run_id=run_id,
            top_k=10
        )
        context_text = "\n---\n".join(retrieved_chunks)

        slm = model_router.get_model(model_router.TASK_EXTRACTION)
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

        response = await structured_slm.ainvoke([HumanMessage(content=prompt)])

        token_count = 0
        if hasattr(response, "usage_metadata") and response.usage_metadata:
            token_count = response.usage_metadata.get("total_tokens", 0)
        elif hasattr(response, "response_metadata") and "token_usage" in response.response_metadata:
            token_count = response.response_metadata["token_usage"].get("total_tokens", 0)

        model_name = getattr(slm, "model_name", "SLM")
        result: AnalysisResult = response

        # Đánh dấu low_confidence nếu kết quả mơ hồ
        if (result.genre.lower() in ["unknown", ""] or
                len(result.themes) < 2 or
                any(getattr(result.sentiment_scores, f) == 0.5
                    for f in ["joy", "tension", "melancholy", "hope", "fear"])):
            result.low_confidence = True

        # ── Stage 1 complete: Trend ──────────────────────────────────────────
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "analyzer",
            "content": f"Thể loại: {result.genre} · {len(result.themes)} chủ đề",
            "model_used": model_name,
            "token_count": token_count
        })

        # ── Stage 2: Sentiment analysis ──────────────────────────────────────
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
        return {"analysis_result": result.model_dump()}

    except Exception as e:
        logger.warning(f"Analyzer API lỗi, dùng mock. Lý do: {e}")

        mock_result = AnalysisResult(
            genre="Tiên Hiệp",
            sentiment_scores={"joy": 0.3, "tension": 0.8, "melancholy": 0.4, "hope": 0.6, "fear": 0.7},
            themes=["Tu Tiên", "Nghịch Thiên Cải Mệnh", "Luân Hồi", "Cô Độc", "Kiên Trì"],
            writing_style="Nhịp truyện chậm, miêu tả chi tiết với trọng tâm lớn vào bối cảnh và nội tâm nhân vật.",
            low_confidence=False
        )

        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "analyzer",
            "content": f"Thể loại: {mock_result.genre} · {len(mock_result.themes)} chủ đề [MOCK]",
            "model_used": "MOCK-SLM",
            "token_count": 0
        })
        await broadcaster.send_event(thread_id, {
            "type": "node_start",
            "agent": "sentiment",
            "content": "Phân tích cảm xúc (mock)...",
            "token_count": 0,
            "model_used": "MOCK-SLM"
        })
        await broadcaster.send_event(thread_id, {
            "type": "node_complete",
            "agent": "sentiment",
            "content": "Cảm xúc: tension=0.80 · hope=0.60 [MOCK]",
            "model_used": "MOCK-SLM",
            "token_count": 0
        })

        return {"analysis_result": mock_result.model_dump()}
