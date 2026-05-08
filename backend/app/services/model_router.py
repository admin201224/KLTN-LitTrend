import logging
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

# ── Task type constants ──────────────────────────────────────────────────────
TASK_EXTRACTION    = "extraction"     # Analyzer initial pass  → Gemini Flash (SLM)
TASK_DEBATE_ANALYST = "debate_analyst" # Analyzer debate reply  → Gemini Flash (analytical, temp=0.3)
TASK_SYNTHESIS     = "synthesis"      # Forecaster / Strategist → GPT-4o (creative, temp=0.7)

# ── Model singletons ─────────────────────────────────────────────────────────
_frontier_model      = None  # GPT-4o — Forecaster / Strategist
_slm_model           = None  # Gemini Flash — initial extraction
_debate_analyst_model = None  # Gemini Flash @ temp=0.3 — Analyzer debate


def _create_model(model_name: str, temperature: float) -> BaseChatModel:
    """Khởi tạo LLM client dựa vào tên model và temperature."""
    settings = get_settings()

    if "gemini" in model_name.lower():
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is missing but a Gemini model was requested.")
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=temperature
        )
    else:
        # OpenAI (gpt-4o, gpt-4-turbo, ...)
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is missing but an OpenAI model was requested.")
        return ChatOpenAI(
            model=model_name,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature
        )


def get_model(task_type: str) -> BaseChatModel:
    """
    Trả về LLM client phù hợp với loại tác vụ.

    Task routing:
    - TASK_EXTRACTION    → SLM (Gemini Flash, temp=0)     — trích xuất nhanh, chính xác
    - TASK_DEBATE_ANALYST → Gemini Flash (temp=0.3)        — Analyzer phản biện, thận trọng
    - TASK_SYNTHESIS     → Frontier LLM (GPT-4o, temp=0.7) — Forecaster/Strategist sáng tạo

    Lý do dùng 2 provider khác nhau (Gemini vs OpenAI):
    - Tránh hiện tượng "vòng lặp đồng thuận sai" do cùng kiến trúc model
    - Đảm bảo phản biện độc lập: Analyzer (Google) vs Forecaster (OpenAI)
    """
    global _frontier_model, _slm_model, _debate_analyst_model
    settings = get_settings()

    if task_type == TASK_SYNTHESIS:
        if _frontier_model is None:
            _frontier_model = _create_model(settings.FRONTIER_LLM_MODEL, 0.7)
            logger.info(
                f"[ModelRouter] Khởi tạo Frontier LLM: {settings.FRONTIER_LLM_MODEL} "
                f"(provider=OpenAI, temp=0.7) — dùng cho Forecaster/Strategist"
            )
        return _frontier_model

    elif task_type == TASK_EXTRACTION:
        if _slm_model is None:
            _slm_model = _create_model(settings.SLM_MODEL, 0)
            logger.info(
                f"[ModelRouter] Khởi tạo SLM: {settings.SLM_MODEL} "
                f"(provider=Google, temp=0) — dùng cho Analyzer extraction"
            )
        return _slm_model

    elif task_type == TASK_DEBATE_ANALYST:
        if _debate_analyst_model is None:
            _debate_analyst_model = _create_model(settings.SLM_MODEL, 0.3)
            logger.info(
                f"[ModelRouter] Khởi tạo Debate Analyst: {settings.SLM_MODEL} "
                f"(provider=Google, temp=0.3) — dùng cho Analyzer debate phản biện"
            )
        return _debate_analyst_model

    else:
        raise ValueError(f"Unknown task type: {task_type}")


def get_model_name(task_type: str) -> str:
    """Trả về tên model hiển thị cho frontend/logging."""
    settings = get_settings()
    if task_type == TASK_SYNTHESIS:
        return settings.FRONTIER_LLM_MODEL   # e.g. "gpt-4o"
    else:
        return settings.SLM_MODEL             # e.g. "gemini-2.0-flash"


def get_model_with_params(task_type: str, llm_params: dict) -> BaseChatModel:
    """
    Trả về model với runtime parameter overrides (temperature, top_p).
    Dùng cho replay runs để override params mà không khởi tạo lại singleton.
    """
    base_model = get_model(task_type)
    bind_kwargs = {}
    if "temperature" in llm_params:
        bind_kwargs["temperature"] = llm_params["temperature"]
    if "top_p" in llm_params:
        bind_kwargs["top_p"] = llm_params["top_p"]
    return base_model.bind(**bind_kwargs) if bind_kwargs else base_model
