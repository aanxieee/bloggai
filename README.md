# BlogGAI

## Project Overview
BlogGAI exposes a LangGraph-powered FastAPI endpoint that turns a topic into an SEO-ready Markdown blog post and, when requested, translates the deliverable into another language. Everything runs through explicit nodes managed by a graph definition so state, routing, and prompts stay visible to an AI engineer.

## Problem Statement
Long-form content creation is inherently multi-step: drafting a title, building a structured body, and optionally translating the result. Simple chains obfuscate the transition between these steps, especially as the workflow must branch when the target language differs from English. This project makes that orchestration explicit.

## Why LangGraph
- **Stateful reasoning**: intermediate artifacts (title, content, language) are persisted as structured state that each node consumes and augments.
- **Routing intelligence**: branching out to translation is conditional on runtime inputs without collapsing responsibilities into one linear prompt.
- **Observability**: the graph definition keeps each node, transition, and fallback explicit, which reinforces the kind of design reviewers look for in production-grade agents.

## Architecture Overview
### State Schema
`BlogState` carries:
- `topic` (required) as the user prompt,
- `current_language` (optional) to trigger routing,
- `blog` (optional) that eventually holds `title` and `content` so downstream nodes can augment it.
State is typed via `TypedDict` to keep keys predictable while remaining JSON-serializable for API responses.

### Nodes and Responsibilities
- `title_creation` seeds the `blog.title` by prompting the LLM for a single SEO-ready headline.
- `content_generation` writes a Markdown blog body while reusing the title and topic.
- `translate_blog` (invoked only when `current_language` is non-English) translates the already generated Markdown without altering the Markdown structure.
Each node is implemented in `BlogNode` and invoked by `StateGraph` via `GraphBuilder`.

### Base Flow (Single-language generation)
`START → title_creation → content_generation → END` — this flow applies when the inferred language is English or omitted.

### Multilingual Flow (Routing-based execution)
`START → title_creation → content_generation → translate_blog → END` — executed whenever `current_language` is provided and does not start with `en`, which introduces conditional branching powered by LangGraph’s `add_conditional_edges`.

## Tools & Stack
- LangGraph (stateful graph orchestration)
- LangChain (LLM interface and invocation)
- LangGraph Studio (`langgraph.json` exposes the graph builder for inspection/debugging)
- LangSmith (optional tracing via environment variables)
- Python (FastAPI service)

## Execution Flow
1. Client POSTs `topic` (and optionally `language`) to `/blogs` on `app.py`.
2. `GroqLLM` wraps `ChatGroq`, reading `GROQ_API_KEY` from the environment and guarding against missing credentials.
3. `GraphBuilder` wires nodes from `BlogNode` into a `StateGraph` along with conditional translation routing.
4. LangGraph executes the compiled graph, passing `BlogState` through each node and returning the final state as JSON.

## How to Run the Project (Local Setup)
1. Copy `.env.example` (if provided) or create `.env` with:
   ```
   GROQ_API_KEY=your_key
   LANGCHAIN_TRACING_V2=true  # optional
   LANGCHAIN_PROJECT=bloggai   # optional
   ```
2. Install dependencies via `pip install -r requirements.txt` (or use `pip install .`/`poetry install` if you prefer). Activate your virtual environment first.
3. Launch the service with `uvicorn app:app --reload --port 8000` and hit `/blogs`.

## Example Input & Output
**Request**
```json
{ "topic": "Agentic AI", "language": "es" }
```
**Response shape**
```json
{
  "data": {
    "topic": "Agentic AI",
    "current_language": "es",
    "blog": {
      "title": "...",
      "content": "# ...\n"
    }
  }
}
```

## Limitations & Future Improvements
- Stronger schema validation (Pydantic models, explicit typing for the nested `blog` dict).
- Structured prompt templates with system/user roles rather than interpolated strings.
- Retry/timeouts and logging around the Groq client for better production resilience.
- Unit tests for routing decisions and contract tests for the FastAPI endpoint.
- Optional persistence/caching so repeated topics reuse prior drafts instead of re-querying the LLM.

## Author Positioning -Connect woth me : [Portfolio](https://www.aanxiee.com/)
BlogGAI showcases the kind of explicit agent orchestration interviewers expect: a graph that keeps prompts, state, and routing visible; separate nodes that encode responsibilities; and a translation branch that is reachable only when needed. The project is concise yet contains enough moving parts (prompt engineering, state typing, conditional routing, FastAPI entry point, and Groq integration) to discuss how you would scale, test, and productionize a LangGraph workflow during a screening conversation.
