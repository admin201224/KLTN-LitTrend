# Story 2.5: Forecaster Agent with Cyclic Logic Circuit Breaker

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want the Forecaster Agent to synthesize commercial potential predictions with a Cyclic debate mechanism that challenges assumptions — but never loops infinitely,
So that I receive a trustworthy, debated forecast with a hard safety guarantee against runaway AI loops.

## Acceptance Criteria

1. **Given** `AnalysisState.analysis_result` is populated
2. **When** the Forecaster node executes
3. **Then** it uses the Frontier LLM to synthesize `forecast_result` with Optimistic/Base/Pessimistic scenarios and confidence scores
4. **And** if `low_confidence: true`, the Cyclic Logic mechanism triggers: Forecaster challenges Analyzer's conclusion and Analyzer may revise
5. **And** the Cyclic debate has a hard `max_retries = 3` circuit breaker — after 3 cycles the last result is accepted unconditionally (NFR4)
6. **And** each debate turn is appended to `AnalysisState.debate_messages` with agent name, content, and timestamp
7. **And** the Forecaster emits: `{"type": "node_complete", "agent": "forecaster", "model_used": "frontier", ...}`
8. **And** total pipeline execution time for a 50k word input is logged and must remain under 300 seconds (NFR1)

## Tasks / Subtasks

- [x] Create `backend/app/agents/forecaster.py`
  - [x] `async def forecaster_node(state: AnalysisState, config: RunnableConfig) -> dict` — LangGraph node function
  - [x] Emit `node_start` event via broadcaster
  - [x] Load `analysis_result` from state and validate as `AnalysisResult`
  - [x] Call Frontier LLM via `model_router.get_model("synthesis")` to produce `ForecastResult` (see schema below)
  - [x] Check `analysis_result["low_confidence"]` — if `True`, enter Cyclic debate loop (see Cyclic Logic section)
  - [x] Append final debate turn to `debate_messages`
  - [x] Record token count: `await run_store.append_token_count(state["run_id"], "forecaster", total_tokens)`
  - [x] Log pipeline start-to-finish elapsed time to the run record
  - [x] Emit `node_complete` event with `model_used: "frontier"`
  - [x] Return `{"forecast_result": result.model_dump(), "debate_messages": new_messages}`
- [x] Define `ForecastResult` Pydantic model in `backend/app/graph/schemas.py`
  ```python
  class ScenarioForecast(BaseModel):
      label: str           # "Optimistic" | "Base" | "Pessimistic"
      revenue_potential: str  # e.g., "High ($2M+ advance potential)"
      confidence: float    # 0.0-1.0
      rationale: str

  class ForecastResult(BaseModel):
      scenarios: list[ScenarioForecast]    # exactly 3 items
      findings: list[str]                  # 3-5 key findings
      recommendations: list[str]           # 3-5 strategic recommendations
      ip_score: float                      # 0.0-10.0 overall IP potential score
      market_fit: str                      # e.g., "Strong fit with adult fantasy market"
      yoy_growth_estimate: float           # percentage, e.g., 12.5 for 12.5%
  ```
- [x] Define `DebateMessage` Pydantic model in `backend/app/graph/schemas.py`
  ```python
  class DebateMessage(BaseModel):
      agent: str       # "forecaster" | "analyzer"
      content: str
      timestamp: str   # ISO8601
      round: int       # debate round number (1-3)
  ```
- [x] Update `backend/app/graph/state.py`
  - [x] Add `debate_messages: Annotated[list[dict], operator.add] = field(default_factory=list)` — uses `operator.add` reducer so each node can append without overwriting
  - [x] Add `forecast_result: dict | None = None`
  - [x] Add `cycle_count: int = 0` — tracks debate iterations for circuit breaker
- [x] Implement Cyclic Logic in `forecaster.py`
  - [x] `MAX_RETRIES = 3` constant at module level
  - [x] If `low_confidence` is `False`: skip debate, produce forecast directly
  - [x] If `low_confidence` is `True`: enter loop:
    1. Forecaster challenges Analyzer: LLM prompt asks "What is uncertain about this analysis?" → append `DebateMessage(agent="forecaster", round=N, ...)`
    2. Re-invoke Analyzer SLM with challenge context → get revised `AnalysisResult` → append `DebateMessage(agent="analyzer", round=N, ...)`
    3. Increment `cycle_count`; if `cycle_count >= MAX_RETRIES`, break unconditionally
    4. Check if `low_confidence` still `True` in revised result; if `False`, break early
  - [x] Emit `{"type": "agent_message", "agent": "forecaster", "content": "Cross-checking with Analyzer (round N)..."}` at start of each debate turn (triggers UX-DR6 visual cue)
- [x] Wire Forecaster node into `backend/app/graph/graph.py`
  - [x] `graph.add_node("forecaster", forecaster_node)`
  - [x] Update edges: `START → scraper → analyzer → forecaster → END`
  - [x] Remove temporary `analyzer → END` edge from Story 2.4
  - [x] This completes the full linear pipeline graph (no conditional edges needed — Cyclic Logic is implemented inside `forecaster_node`, not as graph edges)
- [x] Unit test: `tests/test_forecaster_node.py`
  - [x] Test happy path: `low_confidence=False` → no debate, `ForecastResult` returned
  - [x] Test cyclic path: `low_confidence=True` → mock Analyzer SLM to keep returning low-confidence; assert debate stops after exactly `MAX_RETRIES=3` rounds
  - [x] Assert `debate_messages` list has 2 entries per round (1 forecaster + 1 analyzer)
  - [x] Test that final `forecast_result` is always populated regardless of debate outcome (circuit breaker guarantee)

## Dev Notes

- **Frontier LLM for synthesis only (NFR2):** The Forecaster is the ONLY node that calls `model_router.get_model("synthesis")`. The re-invoked Analyzer during debate still uses `get_model("extraction")`. This maintains the ≥85% SLM task ratio.

- **Cyclic Logic is inside the node, NOT as graph edges:** The simplest correct implementation puts the debate loop inside `forecaster_node` as a Python `while` loop with a counter — NOT as LangGraph conditional edges. LangGraph conditional edges for cyclic paths create checkpoint complexity that's unnecessary for thesis scope. Keep it simple.

  ```python
  MAX_RETRIES = 3
  cycle_count = 0
  analysis = AnalysisResult(**state["analysis_result"])

  while analysis.low_confidence and cycle_count < MAX_RETRIES:
      # Forecaster challenges
      challenge = await frontier_llm.ainvoke(challenge_prompt(analysis))
      debate_messages.append(DebateMessage(agent="forecaster", round=cycle_count+1, ...))
      await broadcaster.send_event(thread_id, {"type": "agent_message", "agent": "forecaster",
                                               "content": f"Cross-checking round {cycle_count+1}..."})

      # Analyzer revises (using SLM)
      slm = model_router.get_model("extraction")
      revised = await slm.with_structured_output(AnalysisResult).ainvoke(revision_prompt(challenge))
      debate_messages.append(DebateMessage(agent="analyzer", round=cycle_count+1, ...))

      analysis = revised
      cycle_count += 1

  # Always produce forecast from final analysis (circuit breaker guarantee)
  forecast = await frontier_llm.with_structured_output(ForecastResult).ainvoke(forecast_prompt(analysis))
  ```

- **`debate_messages` state field uses `operator.add` reducer:** Each node return adds TO the list, not replaces it. Return `{"debate_messages": new_messages_list}` where `new_messages_list` only contains the NEW messages added in this invocation (not the full history).

- **Forecaster prompt template (starting point):**
  ```
  You are a literary market analyst. Based on the following literary analysis, produce a commercial potential forecast.

  Analysis:
  Genre: {genre}
  Themes: {themes}
  Sentiment Profile: {sentiment_scores}
  Writing Style: {writing_style}

  Provide three scenarios (Optimistic, Base, Pessimistic) with revenue potential, confidence score (0-1), and rationale.
  Also provide: 3-5 key findings, 3-5 strategic recommendations, an IP score (0-10), market fit assessment, and YoY growth estimate (%).
  ```

- **Challenge prompt template (Cyclic Logic):**
  ```
  You are reviewing a literary analysis for accuracy. The following analysis has low confidence:
  {analysis}

  Identify specific uncertainties or contradictions. What aspects need re-examination?
  Be specific and actionable.
  ```

- **Timing/NFR1:** Wrap the full node execution in `time.perf_counter()` start/stop. Log elapsed time. If > 300s, log a WARNING (do not crash — the result is still valid). This satisfies the NFR1 observability requirement.

- **`ip_score` and chart data:** The `ForecastResult.ip_score`, `yoy_growth_estimate`, and `scenarios` are the primary data sources for 3 of the 5 charts in Epic 3. The schema defined here is a **hard contract** with `charts.js`. Do not change field names after this story is done without updating Epic 3 stories.

- **`debate_messages` UI contract:** The `round` field in `DebateMessage` enables the "Cross-check Round [N]" divider in the Debate History UI (Story 4.2). Ensure it is always set correctly (1-indexed).

### Project Structure Notes

- `backend/app/agents/forecaster.py` — Forecaster node + Cyclic Logic loop
- `backend/app/graph/schemas.py` — add `ForecastResult`, `ScenarioForecast`, `DebateMessage`
- `backend/app/graph/state.py` — add `forecast_result`, `debate_messages`, `cycle_count` fields
- `backend/app/graph/graph.py` — final complete graph: `START → scraper → analyzer → forecaster → END`
- `tests/test_forecaster_node.py`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#Non-Functional Requirements: NFR1, NFR2, NFR4]
- [Source: _bmad-output/planning-artifacts/architecture.md#Output Schema Contract: Forecaster JSON → charts.js]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.5: Forecaster Agent with Cyclic Logic Circuit Breaker]
- [Source: _bmad-output/planning-artifacts/epics.md#FR4, FR5: Forecaster scenarios and Cyclic Logic]
- [Source: _bmad-output/planning-artifacts/epics.md#UX-DR6: Cross-checking visual cue]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/agents/forecaster.py`
- `backend/app/graph/schemas.py`
- `backend/app/graph/state.py`
- `backend/app/graph/graph.py`
- `tests/test_forecaster_node.py`
