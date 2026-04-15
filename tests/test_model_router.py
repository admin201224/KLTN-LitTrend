import pytest
from langchain_openai import ChatOpenAI
from backend.app.services.model_router import get_model, TASK_EXTRACTION, TASK_SYNTHESIS

def test_model_dispatch():
    # Test getting extraction model
    slm = get_model(TASK_EXTRACTION)
    assert isinstance(slm, ChatOpenAI)
    # The extraction model is initialized with temperature 0
    assert slm.temperature == 0
    
    # Test getting synthesis model
    frontier = get_model(TASK_SYNTHESIS)
    assert isinstance(frontier, ChatOpenAI)
    # The synthesis model is initialized with temperature 0.7
    assert frontier.temperature == 0.7
    
    # Assert they are singletons (same instance on repeated call)
    assert get_model(TASK_EXTRACTION) is slm
    assert get_model(TASK_SYNTHESIS) is frontier
    
    # Assert they are different instances
    assert slm is not frontier

def test_invalid_task():
    with pytest.raises(ValueError):
        get_model("invalid_task")
