from pydantic import BaseModel, Field
from typing import List, Optional

class SentimentScores(BaseModel):
    joy: float = Field(..., description="Score 0.0-1.0 for joy")
    tension: float = Field(..., description="Score 0.0-1.0 for tension")
    melancholy: float = Field(..., description="Score 0.0-1.0 for melancholy")
    hope: float = Field(..., description="Score 0.0-1.0 for hope")
    fear: float = Field(..., description="Score 0.0-1.0 for fear")

class AnalysisResult(BaseModel):
    genre: str = Field(..., description="Primary genre of the novel")
    sentiment_scores: SentimentScores = Field(..., description="Multi-axis sentiment analysis")
    themes: List[str] = Field(..., description="List of thematic elements")
    writing_style: str = Field(..., description="One sentence describing narrative voice and style")
    low_confidence: bool = Field(False, description="True if analysis confidence is below threshold")

class ScenarioForecast(BaseModel):
    label: str = Field(..., description="Optimistic | Base | Pessimistic")
    revenue_potential: str = Field(..., description="E.g., High ($2M+ advance potential)")
    confidence: float = Field(..., description="Score 0.0-1.0")
    rationale: str = Field(..., description="Why this scenario was chosen")
    projections: List[float] = Field(..., description="5 numeric values representing estimated value growth over 5 years")

class ForecastResult(BaseModel):
    scenarios: List[ScenarioForecast] = Field(..., description="Exactly 3 items")
    findings: List[str] = Field(..., description="3-5 key findings")
    recommendations: List[str] = Field(..., description="3-5 strategic recommendations")
    ip_score: float = Field(..., description="0.0-10.0 overall IP potential score")
    market_fit: str = Field(..., description="Market fit assessment")
    yoy_growth_estimate: float = Field(..., description="Percentage, e.g. 12.5")
    suggested_works: List[str] = Field(default_factory=list, description="3-5 similar novels/works with high potential")
    # Market data grounding fields
    data_sources: List[str] = Field(
        default_factory=list,
        description="Cited data sources used in this forecast (e.g. 'China Literature Group Annual Report 2024')"
    )
    market_context_used: bool = Field(
        False,
        description="True if real market data from knowledge base was used in this forecast"
    )

class DebateMessage(BaseModel):
    agent: str = Field(..., description="forecaster | analyzer")
    content: str = Field(..., description="The message content")
    timestamp: str = Field(..., description="ISO8601")
    round: int = Field(..., description="Debate round number (1-3)")
