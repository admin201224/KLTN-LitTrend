from langgraph.graph import StateGraph, START, END
from backend.app.graph.state import AnalysisState
from backend.app.agents.scraper import scraper_node
from backend.app.agents.analyzer import analyzer_node
from backend.app.agents.forecaster import forecaster_node

def create_graph():
    """
    Construct the final LangGraph workflow.
    Path: START -> scraper -> analyzer -> forecaster -> END
    """
    workflow = StateGraph(AnalysisState)
    
    # Add nodes
    workflow.add_node("scraper", scraper_node)
    workflow.add_node("analyzer", analyzer_node)
    workflow.add_node("forecaster", forecaster_node)
    
    # Add edges
    workflow.add_edge(START, "scraper")
    workflow.add_edge("scraper", "analyzer")
    workflow.add_edge("analyzer", "forecaster")
    workflow.add_edge("forecaster", END)
    
    return workflow

# Expose compiled graph without checkpointer for direct access
graph = create_graph().compile()
