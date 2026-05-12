from langgraph.graph import StateGraph, START, END
from backend.app.graph.state import AnalysisState
from backend.app.agents.scraper import scraper_node
from backend.app.agents.analyzer import analyzer_node
from backend.app.agents.forecaster import forecaster_challenge_node, forecaster_finalize_node

def check_confidence_edge(state: AnalysisState):
    """
    Conditional edge function to determine if the pipeline should trigger a debate loop
    or proceed to finalization.
    """
    MAX_DEBATE_ROUNDS = 3
    
    confidence = state.get("confidence_level", "high")
    cycle_count = state.get("cycle_count", 0)
    
    # Nếu Analyzer tự tin hoặc đã đạt số vòng lặp tối đa -> chốt đơn
    if confidence == "high" or cycle_count >= MAX_DEBATE_ROUNDS:
        return "continue_to_report"
    
    # Nếu low confidence -> trigger debate vòng mới
    return "trigger_debate"

from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

def create_graph(conn: sqlite3.Connection = None):
    """
    Construct the final LangGraph workflow with Cyclic Debate pattern.
    Path: START -> scraper -> analyzer <-> forecaster_challenge
                               | (high confidence or max cycles)
                               v
                       forecaster_finalize -> END
    """
    workflow = StateGraph(AnalysisState)
    
    # Add nodes
    workflow.add_node("scraper", scraper_node)
    workflow.add_node("analyzer", analyzer_node)
    workflow.add_node("forecaster_challenge", forecaster_challenge_node)
    workflow.add_node("forecaster_finalize", forecaster_finalize_node)
    
    # Add edges
    workflow.add_edge(START, "scraper")
    workflow.add_edge("scraper", "analyzer")
    
    # Conditional Edge from Analyzer
    workflow.add_conditional_edges(
        "analyzer",
        check_confidence_edge,
        {
            "trigger_debate": "forecaster_challenge",
            "continue_to_report": "forecaster_finalize"
        }
    )
    
    # Loop back from challenge to analyzer to create the cycle
    workflow.add_edge("forecaster_challenge", "analyzer")
    
    # End node
    workflow.add_edge("forecaster_finalize", END)
    
    if conn:
        memory = SqliteSaver(conn)
        return workflow.compile(checkpointer=memory)
    return workflow.compile()
