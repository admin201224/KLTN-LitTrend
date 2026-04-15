# Story 2.4: Analyzer Agent Node

Status: review

<!-- Note: Validation is optional. Run validate-create-story for quality check before dev-story. -->

## Story

As a **user**,
I want the Literary Analyzer Agent to extract genre, sentiment, themes, and writing style from the scraped content,
So that I receive structured analytical insights — not a black-box opinion.

## Acceptance Criteria

1. **Given** `AnalysisState.chunks` is populated from the Scraper node
2. **When** the Analyzer node executes
3. **Then** it queries the Qdrant RAG collection using the SLM for contextual extraction (no Frontier LLM calls)
4. **And** it produces a structured `analysis_result`: `genre`, `sentiment_scores` (multi-axis), `themes` (list), `writing_style` summary
5. **And** it emits: `{"type": "node_complete", "agent": "analyzer", "model_used": "SLM", ...}`
6. **And** `AnalysisState.analysis_result` is populated and accessible to the Forecaster node
7. **And** if analysis confidence is below threshold, the node sets `low_confidence: true` in the result to trigger Cyclic debate

## Tasks / Subtasks

- [x] Create `backend/app/agents/analyzer.py`
  - [x] `async def analyzer_node(state: AnalysisState, config: RunnableConfig) -> dict` — LangGraph node function
  - [x] Emit `node_start` event via `broadcaster.send_event(state["thread_id"], {...})`
  - [x] Retrieve relevant context: call `await rag.retrieve(query="genre sentiment themes writing style", run_id=state["run_id"], top_k=10)`
  - [x] Call SLM via `model_router.get_model("extraction")` with a structured prompt (see Dev Notes for prompt template)
  - [x] Parse LLM response into `AnalysisResult` Pydantic model (see schema below)
  - [x] Compute confidence score: if any field returns `None` or the LLM output cannot be parsed, set `low_confidence=True`
  - [x] Record token count: `await run_store.append_token_count(state["run_id"], "analyzer", token_count)`
  - [x] Emit `node_complete` event: `{"type": "node_complete", "agent": "analyzer", "content": f"Extracted genre={result.genre}, {len(result.themes)} themes", "model_used": "SLM", "token_count": ..., "timestamp": ...}`
  - [x] Return `{"analysis_result": result.model_dump()}`
  - [x] Wrap in try/except — emit error event and re-raise on failure
- [x] Define `AnalysisResult` Pydantic model in `backend/app/graph/schemas.py`
  ```python
  class SentimentScores(BaseModel):
      joy: float       # 0.0-1.0
      tension: float   # 0.0-1.0
      melancholy: float
      hope: float
      fear: float

  class AnalysisResult(BaseModel):
      genre: str
      sentiment_scores: SentimentScores
      themes: list[str]           # e.g., ["redemption", "war", "family"]
      writing_style: str          # e.g., "Literary fiction with epistolary elements"
      low_confidence: bool = False
  ```
- [x] Update `backend/app/graph/state.py` (from Story 1.2)
  - [x] Ensure `analysis_result: dict | None = None` field exists (should already be defined but verify shape matches `AnalysisResult.model_dump()`)
- [x] Wire Analyzer node into `backend/app/graph/graph.py`
  - [x] `graph.add_node("analyzer", analyzer_node)`
  - [x] Update edge: `START → scraper → analyzer` (remove temporary `scraper → END` from Story 2.3)
  - [x] Add temporary `analyzer → END` edge (will be replaced in Story 2.5)
- [x] Unit test: `tests/test_analyzer_node.py`
  - [x] Mock `rag.retrieve()` and `model_router.get_model()` LLM call
  - [x] Assert `analysis_result` dict contains `genre`, `sentiment_scores`, `themes`, `writing_style`
  - [x] Assert `low_confidence=True` when LLM mock returns an unparseable response

## Dev Notes

- **SLM only (NFR2 enforced):** The Analyzer node MUST use `model_router.get_model("extraction")`. It must NEVER call `get_model("synthesis")`. The thesis defense will verify Model Tiering metrics — a mismatch here breaks NFR2.

- **Structured output with Pydantic:** Use LangChain's `.with_structured_output(AnalysisResult)` to coerce the SLM response into the Pydantic schema. This avoids brittle JSON parsing:
  ```python
  slm = model_router.get_model("extraction")
  structured_slm = slm.with_structured_output(AnalysisResult)
  result: AnalysisResult = await structured_slm.ainvoke(prompt)
  ```
  If the SLM doesn't support `with_structured_output`, fall back to a JSON-mode prompt and manual `AnalysisResult.model_validate_json()`.

- **Analyzer prompt template (use as starting point — adjust for your SLM):**
  ```
  You are a literary analysis expert. Analyze the following excerpt from a novel.

  Context from the novel (retrieved from knowledge base):
  {retrieved_chunks}

  Provide a structured analysis with:
  - genre: single genre label (e.g., "Fantasy", "Contemporary Romance", "Thriller")
  - sentiment_scores: scores 0.0-1.0 for each of: joy, tension, melancholy, hope, fear
  - themes: list of 3-7 thematic elements (short phrases)
  - writing_style: one sentence describing narrative voice and style

  Output as valid JSON matching the schema exactly.
  ```

- **Low confidence detection:** Set `low_confidence=True` if:
  - Any `sentiment_scores` field is exactly `0.5` (LLM is guessing)
  - `themes` list has fewer than 2 items
  - `genre` is `"Unknown"` or empty
  - Pydantic validation fails and a fallback default is used

- **Token count:** Use the LangChain `AIMessage.usage_metadata` or `response.response_metadata["token_usage"]` to extract actual token counts from the SLM response. Store the `total_tokens` value.

- **State field contract (from Story 1.2):** Return dict must be `{"analysis_result": dict}` where the dict matches `AnalysisResult.model_dump()`. Downstream Forecaster node reads `state["analysis_result"]` as a plain dict and re-validates it.

- **RAG query strategy:** A single broad query `"genre sentiment themes writing style"` is sufficient for top-k=10 retrieval. The retrieved chunks give the SLM enough textual grounding for accurate extraction. Do NOT query multiple times — this increases latency unnecessarily.

- **`schemas.py` as neutral ground:** `AnalysisResult` and `ForecastResult` (Story 2.5) should live in `backend/app/graph/schemas.py` to avoid circular imports. Agents import from `schemas`, not from each other.

### Project Structure Notes

- `backend/app/agents/analyzer.py` — Analyzer node function
- `backend/app/graph/schemas.py` — Pydantic output schemas (`AnalysisResult`, `SentimentScores`)
- `backend/app/graph/graph.py` — updated edges: `START → scraper → analyzer → END`
- `tests/test_analyzer_node.py`

### References

- [Source: _bmad-output/planning-artifacts/architecture.md#API & Communication Patterns — WebSocket Event Schema]
- [Source: _bmad-output/planning-artifacts/architecture.md#Non-Functional Requirements: NFR2]
- [Source: _bmad-output/planning-artifacts/epics.md#Story 2.4: Analyzer Agent Node]
- [Source: _bmad-output/planning-artifacts/epics.md#FR3: Analyzer extracts genre, sentiment, themes, writing style]

## Dev Agent Record

### Agent Model Used

Claude Sonnet 4.6 (Thinking)

### Debug Log References

### Completion Notes List

### File List

- `backend/app/agents/analyzer.py`
- `backend/app/graph/schemas.py`
- `backend/app/graph/graph.py`
- `tests/test_analyzer_node.py`
