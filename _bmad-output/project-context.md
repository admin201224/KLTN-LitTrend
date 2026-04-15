---
project_name: 'KLTN - LitTrend AI'
user_name: 'Linh'
date: '2026-04-15'
sections_completed:
  ['technology_stack', 'language_rules', 'framework_rules', 'testing_rules', 'quality_rules', 'workflow_rules', 'anti_patterns']
status: 'complete'
rule_count: 36
optimized_for_llm: true
---

# Project Context for AI Agents

_This file contains critical rules and patterns that AI agents must follow when implementing code in this project. Focus on unobvious details that agents might otherwise miss._

---

## Technology Stack & Versions

- **Python 3.12+ (Async-native)**
- **FastAPI (0.115.3)**: Web framework and server.
- **LangGraph (0.2.39)**: Multi-agent orchestration and state management.
- **Qdrant (via Docker)**: Vector database for RAG and shared agent memory.
- **Sentence-Transformers (3.2.1)**: Local `all-MiniLM-L6-v2` for embeddings.
- **Pydantic-Settings (2.6.0)**: Type-safe environment variable management.
- **Aiosqlite (0.20.0)**: Async SQLite for checkpoints and metadata.
- **Vanilla Frontend**: HTML5, Vanilla CSS (CSS Variables), Vanilla JS (ES Modules).
- **Chart.js (4.x)**: Client-side visualization rendering.

---

## Critical Implementation Rules

### Language-Specific Rules

#### Python (Backend)
- **Async-First**: All agent nodes, services, and route handlers must use `async def`. Avoid synchronous blocking calls.
- **Pydantic Validation**: All POST bodies and WebSocket events must be defined using Pydantic models for type safety and validation.
- **Type Hinting**: Mandatory use of type hints for all function arguments and return values.
- **Settings Access**: Always use the `get_settings()` helper (decorated with `@lru_cache`) to access environment variables.

#### JavaScript (Frontend)
- **Native ES Modules**: Use `import/export` syntax exclusively. No bundlers or build steps; keep JS compatible with modern browsers.
- **Functional Approach**: Prefer modular functions over classes for UI logic and API calls.
- **DOM Interaction**: Cache DOM elements in constants (e.g., in `app.js`) instead of repetitive querying.

### Framework-Specific Rules

#### FastAPI
- **Resource Lifespan**: Manage heavy resources (Qdrant client, DB connections) within the `@asynccontextmanager` lifespan in `main.py`.
- **Static Assets**: Serving the frontend via `StaticFiles` mounted at `/`. Keep backend and frontend integrated in the same process for simpler deployment.
- **Cache Control**: Use middleware to set `no-cache` headers for JS/CSS files during development to ensure instant feedback.

#### LangGraph
- **Atomic State Updates**: Agent nodes must return only the specific keys they intend to update in the `State` TypedDict.
- **Checkpointer Persistence**: Use `SqliteSaver` for thread state management to enable "Time Travel" and session recovery.
- **Serialization**: Ensure any complex types in the Graph state are serializable to JSON for WebSocket transmission and persistence.

#### Qdrant & RAG
- **Connection Health**: Verify Qdrant connectivity at backend startup and via the health API before initializing RAG operations.
- **Embedding Alignment**: Strictly use the local `all-MiniLM-L6-v2` model for both indexing and search to prevent vector mismatch.

### Testing Rules

- **Framework**: Use `pytest` with `pytest-asyncio` for all backend testing.
- **Mocking Strategy**: Mandatory mocking of all external LLM APIs (OpenAI, etc.) and remote databases in unit tests to ensure stability and speed.
- **File Naming**: Tests must be placed in the `tests/` directory and prefixed with `test_`.
- **Node Integration Tests**: Each LangGraph agent node must have an isolated test case to verify logic and state transformations.
- **API Testing**: Use FastAPI's `TestClient` or `AsyncClient` to validate REST endpoints and ensure response schemas remain consistent.

### Code Quality & Style Rules

#### Python (Backend)
- **Docstrings**: All API endpoints and major service functions must have a concise docstring explaining functionality.
- **Logging**: Use the standard `logging` library for important lifecycle events. Avoid using `print()`.
- **Descriptive Naming**: Use clear, descriptive variable names (e.g., `analysis_thread_id` instead of `tid`).

#### Frontend (JS/CSS)
- **Consistency**: Use CSS variables defined in `styles.css` for all colors and design tokens. No hardcoded hex codes.
- **Glassmorphism Aesthetic**: Adhere to the modern dark-mode, glassmorphism design identity for all UI components.
- **Modular JS**: Keep JavaScript functions small, focused, and organized by concern (API, Charts, UI).

### Development Workflow Rules

- **Environment Validation**: Use `pydantic-settings` to ensure all required API keys are present at startup. Fail fast if variables are missing or malformed.
- **Docker Integration**: Use `docker-compose.yml` for local development to ensure a consistent environment for Qdrant and the backend.
- **Dependency Management**: Use `uv` for package management. Always commit `uv.lock` to ensure reproducible builds across environments.
- **Data Persistence**: Recognize the `data/` directory for persistence including SQLite databases and Qdrant storage. Do not delete without intent to reset the system.

### Critical Don't-Miss Rules

- **Infinite Loop Prevention**: All cyclic edges in LangGraph must implement `max_retries` or a `recursion_limit` to prevent runaway token usage and agent debates.
- **Async Scrapping**: Never use synchronous networking libraries (like `requests`) inside agent nodes. Always use `httpx` or similar async clients.
- **Settings Consistency**: Never access `os.environ` directly in business logic. Always use the `get_settings()` helper.
- **Security**: Never expose API keys to the frontend. All AI logic must be proxied through the FastAPI backend.
- **Contract Integrity**: Any change to the agent's output JSON schema must be coordinated with `charts.js` to prevent frontend visualization failures.
- **Ethics & Compliance**: Always include a descriptive `User-Agent` and respect `robots.txt` when scraping external literature sources.

---

## Usage Guidelines

**For AI Agents:**
- Read this file before implementing any code.
- Follow ALL rules exactly as documented.
- When in doubt, prefer the more restrictive option.
- Update this file if new patterns emerge.

**For Humans:**
- Keep this file lean and focused on agent needs.
- Update when technology stack changes.
- Review quarterly for outdated rules.
- Remove rules that become obvious over time.

Last Updated: 2026-04-15
