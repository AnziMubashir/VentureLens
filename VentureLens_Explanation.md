# VentureLens — Complete Beginner's Explanation
> *Everything you need to confidently present this project tomorrow.*

---

## 🧠 What Is VentureLens? (The Big Idea)

Imagine you have a startup idea. Normally you'd ask one AI chatbot and get one generic answer.

**VentureLens does something smarter.** It acts like a **virtual boardroom** — it creates three specialized AI "expert" characters, each wearing a different hat, and they all evaluate your idea independently. Then a "Board Chair" AI collects all their opinions, spots where they agree and disagree, and forces them to challenge each other — just like a real investor pitch meeting.

The result: you get a full **Boardroom Report** AND a **Pitch Website** — both generated automatically from the AI analysis.

---

## 🏗️ The Tech Stack — What Tools Were Used and Why

Think of the tech stack like the ingredients of a dish. Here's what each ingredient does:

| Layer | Tool Used | What It Is (In Simple Terms) |
|---|---|---|
| **Frontend (the screen you see)** | React + Vite + Tailwind CSS | The website the user interacts with. React makes it dynamic, Vite makes it fast to build, Tailwind makes it look good. |
| **Backend (the brain behind the screen)** | Python + FastAPI | The server that does all the real work — runs the AI agents, talks to the LLM, manages data. |
| **LLM (the AI engine)** | Google Gemini API | The actual artificial intelligence that generates the analysis. Like the "thinking" part. |
| **SDK (how we talk to Gemini)** | Google GenAI Python SDK (`google-genai`) | A ready-made library so our code can send questions to Gemini and get structured answers back easily. |
| **Data Validation** | Pydantic v2 | A Python tool that enforces strict rules on the AI's output — if Gemini returns something in the wrong format, Pydantic catches it and triggers a retry. |
| **Real-time Updates** | Server-Sent Events (SSE) | A technology that lets the backend "push" live progress updates to the browser — so you see agents working in real time without refreshing the page. |
| **Templating (Pitch Website)** | Jinja2 | Fills in a pre-designed HTML template with the AI's content — like a mail merge for websites. |
| **Storage** | In-memory (Python dictionary) | For this demo, all pitch data is stored in RAM (no database needed). It resets when you restart the server. |

---

## 👥 The Agents — Who Does What

There are **4 AI agents** in VentureLens. Think of them as 4 people sitting around a boardroom table:

### 1. 🟢 Investor Agent
- **Role:** The money person. Thinks purely about business.
- **What it evaluates:** Is there a market? Can you make money? What are the business risks? Who are the competitors?
- **Output includes:** Revenue models, competitive differentiation, commercial risks, recommendations, and a verdict.
- **Implemented in:** `llm.py` → `generate_investor_analysis()` function
- **System prompt in:** `prompts.py` → `INVESTOR_AGENT_SYSTEM_PROMPT`

### 2. 🔵 Technical Agent
- **Role:** The engineer. Thinks purely about how to build it.
- **What it evaluates:** Can this actually be built? What tech stack should it use? What's realistic for an MVP? What could break?
- **Output includes:** Feasibility assessment, recommended stack, architecture overview, MVP scope, technical risks, verdict.
- **Implemented in:** `llm.py` → `generate_technical_analysis()` function

### 3. 🟣 User Agent
- **Role:** The UX person. Thinks purely about the end user.
- **What it evaluates:** Who exactly are the users? Do they really have this pain? Will they actually adopt this? What features do they need?
- **Output includes:** Target personas, pain points, user value proposition, adoption barriers, key features, verdict.
- **Implemented in:** `llm.py` → `generate_user_analysis()` function

### 4. 👑 Board Chair (Main Agent / Orchestrator)
- **Role:** The boss. Coordinates everything, doesn't do domain analysis but synthesizes all results.
- **What it does:** Collects all three agents' outputs → finds agreements and conflicts → then after the challenge stage → produces the final verdict.
- **Implemented in:** `llm.py` → `generate_initial_synthesis()`, `generate_final_synthesis()`, `generate_pitch_content()`
- **Important:** The Board Chair is NOT a free-roaming AI. It's deterministic orchestration code (Python) that makes structured LLM calls at specific points. This makes the system predictable.

> **Key Rule:** Agents never talk to each other directly. ALL communication goes through the Board Chair / orchestrator. It controls what each agent sees.

---

## 🔄 The Workflow — Step by Step (Chronological)

Here's exactly what happens when a user submits an idea:

```
User submits idea
       │
       ▼
  Stage 1 ─────────────────────────────────────────────────────
  Investor Agent  ──┐
  Technical Agent ──┼── All 3 run AT THE SAME TIME (parallel)
  User Agent      ──┘
       │
       ▼
  Stage 2 ─────────────────────────────────────────────────────
  Board Chair reads all 3 outputs
  → Writes Initial Synthesis:
      • Executive Summary
      • Where agents AGREE
      • Where agents CONFLICT
      • Cross-domain dependencies
  → This is shown to the user immediately
       │
       ▼  (User clicks "Challenge My Idea" button)
       │
  Stage 3 ─────────────────────────────────────────────────────
  "Challenge My Idea"
  → Each agent gets to read the OTHER agents' findings
  → They write critiques: "I challenge this claim because..."
  → 3-4 specific challenges produced
       │
       ▼
  Stage 4 ─────────────────────────────────────────────────────
  Board Chair reads ALL critiques
  → Produces Refined Analysis:
      • Validated strengths (things everyone agrees are good)
      • Critical risks
      • Explicit trade-offs resolved (e.g., "Investor wanted X, Tech said no, we decided Y")
      • Actionable MVP scope
      • Final Board Chair Verdict
       │
       ▼
  Stage 5 ─────────────────────────────────────────────────────
  Boardroom Report generated (Markdown document, 10 sections)
       │
       ▼
  Stage 6 ─────────────────────────────────────────────────────
  Pitch Content JSON → Jinja2 HTML template → Standalone pitch website
```

---

## 🏛️ Multi-Agent Architecture — How It's Structured

This is the key concept for your presentation. Here's the architecture explained simply:

```
                    ┌─────────────────────────────────┐
                    │         ORCHESTRATOR             │
                    │   (orchestrator.py - main.py)    │
                    │  Controls the whole pipeline      │
                    └───────────┬─────────────────────┘
                                │
              ┌─────────────────┼─────────────────┐
              │                 │                  │
    ┌─────────▼──────┐  ┌───────▼──────┐  ┌───────▼──────┐
    │ Investor Agent │  │ Tech Agent   │  │ User Agent   │
    │  (llm.py)      │  │  (llm.py)    │  │  (llm.py)    │
    └─────────┬──────┘  └───────┬──────┘  └───────┬──────┘
              │                 │                  │
              └─────────────────┴──────────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │      Board Chair         │
                    │   (llm.py synthesis fns) │
                    └───────────┬──────────────┘
                                │
                    ┌───────────▼──────────────┐
                    │   Deliverables           │
                    │   (deliverables.py)      │
                    │  Report + Pitch Website   │
                    └──────────────────────────┘
```

**How it works in code:**
- `orchestrator.py` is the traffic controller — it calls agents, tracks status, publishes events
- `llm.py` contains both the **MockProvider** and **GeminiProvider** — the actual implementations
- `main.py` is the API server — it exposes endpoints the frontend calls
- `prompts.py` stores each agent's "personality" as text — these are the instructions sent to Gemini
- `schemas.py` defines the exact JSON format each agent must return

---

## ⚙️ How LLM Calls Work in Code (Simple Explanation)

When an agent needs to "think", here's what actually happens:

1. **Build a prompt** — combine the agent's system instructions (from `prompts.py`) with the user's idea details
2. **Call Gemini** — send the prompt to `gemini-1.5-flash` via the Google GenAI SDK
3. **Force JSON output** — tell Gemini: "you MUST return valid JSON matching this exact schema"
4. **Validate** — Pydantic checks the JSON. If it's wrong → retry once. If it fails twice → fall back to Mock.
5. **Return structured data** — a Python object with guaranteed fields (not a blob of text)

```python
# Simplified version of what happens:
response = await gemini_client.generate_content(
    model="gemini-3.5-flash-lite",           # Model set in .env / config.py
    contents=user_prompt,
    config=GenerateContentConfig(
        system_instruction=INVESTOR_AGENT_SYSTEM_PROMPT,  # Agent's personality
        response_mime_type="application/json",           # Force JSON
        response_schema=InvestorAnalysis,                # Enforce this exact shape
        temperature=0.7,
    )
)
result = InvestorAnalysis.model_validate_json(response.text)  # Pydantic validation
```

This is what makes it a **structured multi-agent system** — the AI doesn't just return free text, it returns validated data objects that the system can process programmatically.

---

## 🔌 Offline Mode (Mock Mode) — How It Works

This is a standout feature. Here's the full picture:

### The Problem It Solves
- University Wi-Fi might be unstable during demo
- Gemini API has usage quotas (costs money / rate limits)
- You need 100% predictable, instant results during a live presentation

### How It's Implemented

There are **two providers** that implement the exact same interface:

| | `MockProvider` | `GeminiProvider` |
|---|---|---|
| **Where** | `llm.py` lines 69-253 | `llm.py` lines 260-453 |
| **Internet needed?** | ❌ No | ✅ Yes |
| **Speed** | Instant (0.2s simulated delay) | 5-15 seconds |
| **Response** | Pre-written, hardcoded answers that use your idea's name/problem | Real AI-generated analysis |
| **Cost** | Zero | Uses API quota |

The **switch is one line** in `backend/.env`:
```env
LLM_MODE=mock    # → Uses MockProvider (offline, instant)
LLM_MODE=live    # → Uses GeminiProvider (real Gemini AI)
```

The factory function in `llm.py` reads this setting and returns the right provider:
```python
def get_llm_provider():
    if settings.llm_mode == "live" and settings.gemini_api_key:
        return GeminiProvider(api_key=settings.gemini_api_key)
    return MockProvider()  # default fallback
```

**Smart fallback:** Even in live mode, if Gemini fails twice (quota, network error), it automatically falls back to `MockProvider` — so the demo never crashes.

**Mock outputs are NOT generic** — they use your actual idea's `name`, `problem`, and `target_users` fields to personalize the responses, so they look realistic.

> **During demo:** Show mock mode first (instant, reliable), then optionally switch to live mode to show real AI.

---

## 📡 Real-Time Updates — How the Live Progress Works

When you submit an idea, you don't just wait and see the final result. You watch each agent work in real time. This is done with **Server-Sent Events (SSE)**.

**Simple analogy:** SSE is like a radio broadcast. The backend is the radio station; the frontend is the listener. The backend keeps "broadcasting" updates as they happen, without the frontend having to ask repeatedly.

**How it works:**
1. Frontend opens a connection to `/api/pitches/{id}/events` and listens
2. Backend runs agents in the background
3. After each stage completes, backend "broadcasts" an event: `stage1_complete`, `stage2_complete`, etc.
4. Frontend receives each event and updates the UI in real time
5. When `pipeline_completed` is received, frontend fetches the full final record

---

## 📁 File-by-File Map — What Does What

```
backend/
  app/
    main.py          → The API server. Defines all HTTP endpoints (/api/pitches, /api/knowledge, /api/health, etc.)
    orchestrator.py  → The pipeline controller. Runs RAG retrieval + stages 1-6, manages state, publishes SSE events
    rag.py           → Lightweight RAG pipeline. Curated 8-doc startup/engineering knowledge base + TF-IDF retriever
    llm.py           → The LLM layer. MockProvider + GeminiProvider. All 7 AI functions live here.
    prompts.py       → The agents' "personalities". 7 system prompt strings, one per AI function.
    schemas.py       → Data contracts. Pydantic models for every input/output in the pipeline.
    deliverables.py  → Report + pitch site generators. Pure Python string/template rendering.
    config.py        → Reads .env settings (LLM_MODE, GEMINI_API_KEY, CORS_ORIGINS, etc.)
    templates/
      pitch_site.html → The HTML template for the pitch website (filled by Jinja2)

frontend/
  vercel.json             → Vercel SPA routing config
  src/
    App.tsx               → Main React component. Orchestrates UI state and SSE subscription.
    api.ts                → All HTTP calls to the backend (uses VITE_API_URL in production)
    types.ts              → TypeScript type definitions matching the backend schemas
    components/
      IdeaForm.tsx          → The submission form (Stage 0 UI)
      KnowledgeBasePanel.tsx → Collapsible RAG Knowledge Base viewer & custom document uploader
      RagContextCard.tsx    → Displays the top 3 retrieved RAG benchmarks for the active pitch
      AgentStatusGrid.tsx   → The live status dashboard (shows each agent's progress)
      Stage1Findings.tsx    → Displays Investor/Tech/User tabs after Stage 1
      InitialSynthesisCard.tsx → Shows Board Chair's initial synthesis + Challenge button
      ChallengeSection.tsx  → Shows cross-critiques from Stage 3
      RefinedAnalysisCard.tsx → Shows final refined analysis from Stage 4
      DeliverablesHub.tsx   → Report + Pitch Website tabs with download buttons
      Header.tsx            → Top navigation + Mode badge (LIVE/MOCK)
      DisclaimerBanner.tsx  → "Not financial advice" disclaimer
```

---

## 🔄 Data Flow Summary

```
User fills form
    → frontend IdeaForm.tsx
        → POST /api/pitches (api.ts)
            → main.py creates pitch record
                → orchestrator.py runs Stage 1 in background
                    → llm.py calls MockProvider/GeminiProvider
                        → prompts.py provides system instructions
                            → Gemini returns JSON
                                → schemas.py validates it
                                    → SSE event pushed to frontend
                                        → App.tsx updates UI state
                                            → Stage components render results
```

---

## 💡 Key Concepts to Explain in Your Presentation

### 1. "Why multiple agents instead of one?"
One AI asked "is this a good idea?" gives one perspective. Three specialized agents each stay in their lane — the Investor only thinks about money, the Tech agent only thinks about engineering, the User agent only thinks about people. This creates **genuine tension and trade-offs** that a single AI wouldn't surface.

### 2. "What is structured output / JSON schema enforcement?"
Normal AI returns free text. We configure Gemini to return **strict JSON** matching a predefined schema. If it doesn't, we retry. This means our backend can process the AI's output like any structured data — no guessing, no parsing.

### 3. "What is the Challenge My Idea stage?"
It's the system forcing the agents to **disagree with each other**. Stage 1 gives each agent their own opinion. Stage 3 gives each agent the *other agents'* opinions and says "find the flaws." This prevents the first analysis from being taken as final truth.

### 4. "How does offline/mock mode work?"
One `.env` variable switches between two classes that implement the same interface. `MockProvider` returns hardcoded-but-realistic responses instantly. `GeminiProvider` calls the real AI. The rest of the system doesn't care which one it's using — it just calls the same functions.

### 5. "What is the Board Chair?"
The Board Chair is NOT a separate AI with its own persona roaming around. It's the **orchestration code** (Python) that makes specific, structured LLM calls at specific points in the pipeline. It's deterministic — it always follows the same sequence of steps. This keeps the system reliable and debuggable.

### 6. "How does the RAG Pipeline work?"
**RAG (Retrieval-Augmented Generation)** gives the AI agents real, curated domain knowledge before they start analyzing your idea — so they don't rely purely on generic memory.
- **Knowledge Base (`backend/app/rag.py`):** Holds 8 curated startup, architecture, and UX benchmark documents (e.g., SaaS unit economics, marketplace cold-start playbooks, lean MVP patterns, UX onboarding rules). Users can also add their own custom reference documents via the UI (`POST /api/knowledge`).
- **Retrieval (TF-IDF Cosine Similarity):** When you submit an idea, the backend scores every document in the knowledge base against your idea description using pure-Python TF-IDF cosine similarity (fast, zero heavy ML dependencies, works offline and in production).
- **Augmentation:** The top 3 matching snippets are stored on the pitch, streamed to the UI (`rag_retrieved` SSE event -> `RagContextCard.tsx`), and injected directly into the Investor, Technical, and User agent prompts so their advice is grounded in those benchmarks.

### 7. "How is it deployed (Render + Vercel)?"
- **Frontend on Vercel:** Hosts the React + Vite app (`frontend/`). Uses `VITE_API_URL` to point to the backend and `frontend/vercel.json` for SPA routing.
- **Backend on Render:** Hosts the FastAPI server (`backend/`) as a persistent Python web service (defined in `render.yaml`). We use Render for the backend instead of Vercel serverless because our app uses in-memory pitch storage, background tasks, and long-lived SSE streams (`EventSource`).

---

## 🧪 The Test Suite

There are automated tests in `backend/tests/`. Running them proves:
- All API endpoints work correctly
- RAG retrieval and custom knowledge document indexing work (`test_rag.py`)
- Schema validation catches bad data
- Mock mode runs the entire pipeline end-to-end without internet
- Gemini fallback logic activates correctly
- Markdown report generates properly
- HTML pitch site renders without errors

**Run with:** `backend\.venv\Scripts\python.exe -m pytest backend\tests`  
**Expected:** `13 passed` ✅

---

## 🚀 Summary Cheat Sheet for Presentation

| Question | Answer |
|---|---|
| **What is it?** | A virtual AI boardroom that evaluates startup ideas with 3 specialized AI agents + a coordinator |
| **What LLM?** | Google Gemini (specifically `gemini-3.5-flash-lite`) |
| **What SDK?** | Google GenAI Python SDK (`google-genai` library) |
| **How many agents?** | 4 — Investor, Technical, User (specialists) + Board Chair (orchestrator) |
| **Multi-agent architecture?** | Sequential pipeline with parallel stages, all routed through orchestrator |
| **Offline mode?** | `LLM_MODE=mock` → MockProvider class → instant, hardcoded, realistic responses, zero internet |
| **Real-time UI updates?** | Server-Sent Events (SSE) — backend broadcasts stage progress to frontend |
| **Output format enforcement?** | Pydantic v2 schemas + Gemini JSON mode → structured, validated agent outputs |
| **Final deliverables?** | Markdown Boardroom Report + Standalone HTML Pitch Website |
| **Backend?** | Python + FastAPI (async) |
| **Frontend?** | React 18 + Vite + Tailwind CSS |
| **RAG Pipeline?** | Pure-Python TF-IDF retriever over curated startup/tech/UX benchmarks + custom doc upload |
| **Deployment?** | Frontend on Vercel (`VITE_API_URL`), Backend on Render (`render.yaml`) |
| **Why no database?** | In-memory storage (Python dict) — sufficient for a single-session university demo |
