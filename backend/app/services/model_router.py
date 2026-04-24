import logging
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from backend.app.core.config import get_settings

logger = logging.getLogger(__name__)

TASK_EXTRACTION = "extraction"
TASK_SYNTHESIS = "synthesis"

# Singletons for models
_frontier_model = None
_slm_model = None

def _create_model(model_name: str, temperature: float) -> BaseChatModel:
    settings = get_settings()
    
    # Logic to route based on model name or available keys
    if "gemini" in model_name.lower():
        if not settings.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is missing but a Gemini model was requested.")
        return ChatGoogleGenerativeAI(
            model=model_name,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=temperature
        )
    else:
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is missing but an OpenAI model was requested.")
        return ChatOpenAI(
            model=model_name,
            api_key=settings.OPENAI_API_KEY,
            temperature=temperature
        )

def get_model(task_type: str) -> BaseChatModel:
    """
    Returns the appropriate LLM client based on task type.
    - extraction: SLM client (gemini-1.5-flash)
    - synthesis: Frontier LLM client (gemini-1.5-pro)
    """
    global _frontier_model, _slm_model
    settings = get_settings()
    
    if task_type == TASK_SYNTHESIS:
        if _frontier_model is None:
            _frontier_model = _create_model(settings.FRONTIER_LLM_MODEL, 0.7)
            logger.info(f"Initialized Frontier LLM: {settings.FRONTIER_LLM_MODEL}")
        return _frontier_model
        
    elif task_type == TASK_EXTRACTION:
        if _slm_model is None:
            _slm_model = _create_model(settings.SLM_MODEL, 0)
            logger.info(f"Initialized SLM: {settings.SLM_MODEL}")
        return _slm_model
    
    else:
        raise ValueError(f"Unknown task type: {task_type}")

def get_model_with_params(task_type: str, llm_params: dict) -> BaseChatModel:
    """
    Returns the model with runtime parameter overrides (temperature, top_p).
    Used by replay runs to honour parameter overrides without re-initialising the singleton.
    """
    base_model = get_model(task_type)
    bind_kwargs = {}
    if "temperature" in llm_params:
        bind_kwargs["temperature"] = llm_params["temperature"]
    if "top_p" in llm_params:
        bind_kwargs["top_p"] = llm_params["top_p"]
    return base_model.bind(**bind_kwargs) if bind_kwargs else base_model

