# VentureLens: Software Requirements Specification (SRS)

**Document Version:** 2.0.0  
**Standard:** IEEE Std 830-1998 / ISO/IEC/IEEE 29148 Aligned  
**System Name:** VentureLens — AI Virtual Boardroom  
**Project Repository:** `VentureLens`  

---

## Table of Contents
1. [Introduction](#1-introduction)
2. [Overall Description](#2-overall-description)
3. [External Interface Requirements](#3-external-interface-requirements)
4. [System Features & Functional Requirements](#4-system-features--functional-requirements)
5. [System Models (UML)](#5-system-models-uml)
6. [Data Dictionary & Schema Specifications](#6-data-dictionary--schema-specifications)
7. [Non-Functional Requirements](#7-non-functional-requirements)
8. [Requirements Traceability Matrix (RTM)](#8-requirements-traceability-matrix-rtm)

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, interface, and architectural requirements for **VentureLens**, a multi-agent AI virtual boardroom application. It is intended to serve as the authoritative reference for system design, academic evaluation, UML modeling, implementation, and verification.

### 1.2 Document Conventions
- **Requirement IDs:** Functional requirements are prefixed `FR-XX`, non-functional requirements `NFR-XX`, and use cases `UC-XX`.
- **Priority Levels:** `Must Have` (core pipeline), `Should Have` (enhanced UX/export), `Could Have` (optional extension).
- **Code References:** Exact symbol names and file paths from the `VentureLens` codebase are formatted in `monospace`.

### 1.3 Intended Audience
- **Software Engineering Evaluators & Faculty:** To assess requirements completeness, architectural rigor, and UML modeling.
- **Developers & Maintainers:** To understand backend orchestration, Pydantic schemas, LLM provider abstractions, and frontend integration.
- **End Users (Founders, Students, Product Builders):** To understand system capabilities, inputs, and deliverables.

### 1.4 System Scope
VentureLens evaluates early-stage startup, product, and software concepts using a structured multi-agent panel rather than a single generic chatbot. A user submits a structured venture concept through a React Single-Page Application (SPA). An asynchronous FastAPI backend orchestrates three specialized domain agents (**Investor**, **Technical**, and **User**) alongside an executive **Board Chair** across a two-phase evaluation pipeline:
1. **Phase 1 (Stages 1–2):** Parallel specialist analysis followed by an initial Board Chair synthesis identifying agreements, conflicts, and cross-domain dependencies.
2. **Phase 2 (Stages 3–6):** User-triggered **"Challenge My Idea"** cross-critique cycle, refined Board Chair synthesis, and compilation of two synchronized deliverables: a **Boardroom Report** (Markdown) and a **Standalone Pitch Website** (single-file HTML).

The system supports both **Live Mode** (Google Gemini API via `google-genai`) and **Deterministic Mock Mode** (offline-safe demonstration engine with automatic fallback).

### 1.5 Definitions, Acronyms, and Abbreviations
| Term / Acronym | Definition |
|---|---|
| **SRS** | Software Requirements Specification |
| **SPA** | Single-Page Application |
| **SSE** | Server-Sent Events (`text/event-stream`) for unidirectional real-time server-to-client updates |
| **LLM** | Large Language Model |
| **MVP** | Minimum Viable Product |
| **REST** | Representational State Transfer |
| **CORS** | Cross-Origin Resource Sharing |
| **XSS** | Cross-Site Scripting |
| **Mock Mode** | Deterministic offline execution mode (`LLM_MODE=mock`) requiring no API key or internet access |

### 1.6 References
- `README.md` — Project overview and setup instructions
- `docs/Product_Requirements_Document.md` — Product vision and user goals
- `docs/IMPLEMENTATION_PLAN.md` — Technical milestones and architecture plan
- `docs/UI_UX_Design.md` — Frontend layout and interaction design
- `backend/app/schemas.py` — Canonical Pydantic v2 data models
- `backend/app/main.py` — FastAPI REST & SSE endpoint definitions
- `backend/app/orchestrator.py` — Asynchronous pipeline state machine

---

## 2. Overall Description

### 2.1 Product Perspective
VentureLens is a standalone, two-tier web application designed to run locally or in a standard cloud container without external database servers:
- **Client Tier (`frontend/`):** React 18 + TypeScript + Vite + Tailwind CSS SPA communicating with the backend over HTTP/REST and SSE.
- **Server Tier (`backend/`):** Python 3.11+ FastAPI asynchronous server hosting the pipeline orchestrator (`orchestrator.py`), LLM provider abstraction (`llm.py`), system prompts (`prompts.py`), schema validators (`schemas.py`), and deliverable compilers (`deliverables.py`).
- **External AI Service (Optional):** Google Gemini API (`google-genai` SDK) when `LLM_MODE=live`.

### 2.2 Product Functions
1. **Venture Idea Intake & Sample Loading:** Validated submission form (`IdeaInput`) plus 1-click curated sample ideas (`CampusBite`, `DevPulse`).
2. **Parallel Specialist Evaluation (Stage 1):** Concurrent execution of Investor, Technical, and User agents via `asyncio.gather`.
3. **Initial Board Chair Synthesis (Stage 2):** Consolidation of agreements, conflicting perspectives, and cross-domain dependencies (`InitialSynthesis`).
4. **Real-Time Progress Streaming:** Live stage-by-stage updates pushed to the browser via SSE (`/api/pitches/{pitch_id}/events`).
5. **Interactive "Challenge My Idea" Cross-Critique (Stage 3):** User-authorized cross-examination where agents challenge peer claims (`ChallengeAnalysis`).
6. **Refined Final Synthesis (Stage 4):** Resolution of trade-offs, actionable MVP scoping, and final Board Chair verdict (`RefinedAnalysis`).
7. **Dual Deliverable Generation (Stages 5–6):** Exportable Markdown Boardroom Report (`/report`) and standalone Jinja2 HTML Pitch Website (`/site`).

### 2.3 User Classes and Characteristics
| User Class | Description | Technical Expertise | Primary Goals |
|---|---|---|---|
| **Entrepreneur / Student Builder** | Early-stage founder or student testing a product concept | Low to Moderate | Stress-test assumptions, uncover blind spots, generate an MVP scope and pitch page |
| **Academic Evaluator / Faculty** | Instructor or reviewer assessing the software engineering project | High | Inspect multi-agent orchestration, fault tolerance, live/mock parity, and deliverables |
| **Developer / Maintainer** | Engineer extending prompts, schemas, or UI components | High | Modify `prompts.py`, `schemas.py`, `llm.py`, or React components cleanly |

### 2.4 Operating Environment
- **Client:** Modern evergreen web browsers (Chrome, Edge, Firefox, Safari) with JavaScript and `EventSource` (SSE) support.
- **Server Runtime:** Python 3.11+ on Windows, macOS, or Linux; Node.js 18+ for frontend build/dev server.
- **Default Ports:** Backend on `127.0.0.1:8000` (`uvicorn app.main:app`); Frontend Vite dev server on `localhost:5173`.
- **Storage:** Thread-safe in-memory Python dictionary (`PITCHES: Dict[str, PitchRecord]`) for zero-dependency demonstration sessions.

### 2.5 Design and Implementation Constraints
1. **No Direct Agent-to-Agent Communication:** All specialist agents communicate strictly through the deterministic Python orchestrator (`orchestrator.py`), ensuring predictable state transitions.
2. **Strict Schema Enforcement:** All LLM responses must conform to Pydantic v2 models (`schemas.py`); malformed outputs trigger a retry and graceful fallback.
3. **Zero External Assets in Pitch Site:** The compiled HTML pitch site (`backend/app/templates/pitch_site.html`) must embed all CSS/layout inline so it renders completely offline.
4. **In-Memory Persistence Scope:** Pitch records persist only for the lifetime of the backend process; restarting the server clears `PITCHES`.

### 2.6 Assumptions and Dependencies
- **Live Mode Dependency:** Requires a valid `GEMINI_API_KEY` in `backend/.env` and outbound HTTPS access to Google Gemini APIs.
- **Mock Mode Independence:** When `LLM_MODE=mock` (default fallback), the system assumes zero external network availability.
- **Educational Disclaimer:** VentureLens provides analytical ideation feedback, not legal, financial, or investment advice (`DisclaimerBanner.tsx`).

---

## 3. External Interface Requirements

### 3.1 User Interfaces
The frontend SPA (`frontend/src/App.tsx`) presents a single-page boardroom workspace composed of:
- `Header.tsx`: Application branding and active operating mode indicator (`mock` vs `live`).
- `DisclaimerBanner.tsx`: Educational/non-advisory notice.
- `IdeaForm.tsx`: Venture intake form with field validation and 1-click sample loaders (`CampusBite`, `DevPulse`).
- `AgentStatusGrid.tsx`: Live status cards for Investor, Technical, User, and Board Chair agents driven by SSE events.
- `Stage1Findings.tsx`: Tabbed/grid view of Stage 1 specialist analyses.
- `InitialSynthesisCard.tsx`: Stage 2 Board Chair summary, agreements, conflicts, and dependencies.
- `ChallengeSection.tsx`: Explicit **"Challenge My Idea"** trigger button and Stage 3 cross-critique cards.
- `RefinedAnalysisCard.tsx`: Stage 4 resolved trade-offs, actionable MVP scope, and final verdict.
- `DeliverablesHub.tsx`: Live iframe preview and download actions for the Boardroom Report (`.md`) and Standalone Pitch Website (`.html`).

### 3.2 Software & API Interfaces

| Method | Endpoint | Request Body / Params | Response (`200 OK`) | Error Codes | Description |
|---|---|---|---|---|---|
| `GET` | `/api/health` | None | `{status, app, mode, gemini_model}` | — | Returns backend health and active LLM mode |
| `GET` | `/api/samples` | None | `List[SampleIdea]` | — | Returns curated sample venture ideas |
| `POST` | `/api/pitches` | `IdeaInput` (JSON) | `PitchRecord` | `422` (Validation) | Creates pitch record and starts Stage 1 & 2 |
| `GET` | `/api/pitches` | None | `List[PitchRecord]` | — | Lists all in-memory pitch records |
| `GET` | `/api/pitches/{pitch_id}` | `pitch_id` (path) | `PitchRecord` | `404` | Retrieves full state for a specific pitch |
| `POST` | `/api/pitches/{pitch_id}/challenge` | `pitch_id` (path) | `PitchRecord` | `400`, `404` | Triggers Stage 3, Stage 4, and deliverables |
| `GET` | `/api/pitches/{pitch_id}/report` | `pitch_id` (path) | `text/markdown` | `400`, `404` | Returns compiled Boardroom Report Markdown |
| `GET` | `/api/pitches/{pitch_id}/site` | `pitch_id` (path) | `text/html` | `400`, `404` | Returns standalone HTML pitch website |
| `GET` | `/api/pitches/{pitch_id}/events` | `pitch_id` (path) | `text/event-stream` | `404` | Streams real-time SSE pipeline events |

### 3.3 Communications Interfaces
- **HTTP/1.1 & JSON:** All REST requests and responses use UTF-8 JSON payloads validated by FastAPI and Pydantic v2.
- **Server-Sent Events (SSE):** Unidirectional event stream emitting `stage1_started`, `stage1_complete`, `stage2_started`, `stage2_complete`, `stage3_started`, `stage3_complete`, `stage4_started`, `pipeline_completed`, and `pipeline_error`.
- **CORS:** Configured via `CORSMiddleware` in `main.py` to permit local SPA requests during development.

---

## 4. System Features & Functional Requirements

### 4.1 Functional Requirements Specification

| ID | Requirement Title | Priority | Description |
|---|---|---|---|
| **FR-01** | Venture Idea Submission | Must Have | Validate `IdeaInput` (`name`, `description`, `problem`, `target_users`, `proposed_solution`) against min/max length constraints and initialize a `PitchRecord` with a UUID. |
| **FR-02** | Sample Idea Pre-Loading | Should Have | Provide `GET /api/samples` returning pre-configured `SampleIdea` objects (`CampusBite`, `DevPulse`) to populate the intake form in one click. |
| **FR-03** | Parallel Specialist Analysis | Must Have | Execute `generate_investor_analysis`, `generate_technical_analysis`, and `generate_user_analysis` concurrently using `asyncio.gather` and store results in `SpecialistOutputs`. |
| **FR-04** | Initial Board Chair Synthesis | Must Have | Synthesize Stage 1 outputs into `InitialSynthesis` (`executive_summary`, `key_agreements`, `conflicting_perspectives`, `cross_dependencies`) and transition status to `awaiting_challenge`. |
| **FR-05** | Real-Time SSE Streaming | Must Have | Maintain per-pitch `asyncio.Queue` subscribers and push JSON-encoded stage transition events over `text/event-stream`. |
| **FR-06** | Interactive Challenge Trigger | Must Have | Require explicit user invocation of `POST /api/pitches/{pitch_id}/challenge` while status is `awaiting_challenge` before executing Stage 3. |
| **FR-07** | Cross-Agent Critique Execution | Must Have | Generate `ChallengeAnalysis` containing `CritiqueItem` entries (`source_agent`, `target_agent`, `challenged_claim`, `concern`, `suggested_pivot`). |
| **FR-08** | Refined Final Synthesis | Must Have | Synthesize all prior outputs into `RefinedAnalysis` (`synthesized_strengths`, `critical_risks`, `trade_offs_made`, `refined_recommendations`, `actionable_mvp`, `final_chair_verdict`). |
| **FR-09** | Boardroom Report Export | Must Have | Compile `PitchRecord` data into a structured Markdown document (`boardroom_report_md`) served via `/api/pitches/{pitch_id}/report`. |
| **FR-10** | Standalone Pitch Site Export | Must Have | Generate `PitchContent` and render `templates/pitch_site.html` via Jinja2 with autoescaping and inline CSS (`pitch_site_html`), served via `/api/pitches/{pitch_id}/site`. |
| **FR-11** | Deterministic Mock Mode | Must Have | Provide `MockProvider` implementing all LLM methods offline with personalized idea fields and zero external network calls. |
| **FR-12** | Live Gemini Integration & Fallback | Must Have | Provide `GeminiProvider` using `google-genai` with structured JSON schema enforcement, single-retry resilience, and automatic fallback to `MockProvider` on failure. |

### 4.2 Key Use Case Specifications

#### UC-01: Submit Venture Idea & Run Initial Boardroom Evaluation
- **Primary Actor:** Entrepreneur / Evaluator
- **Preconditions:** Backend is running; frontend SPA is loaded.
- **Main Flow:**
  1. User enters venture details (or clicks a Sample Idea button) and submits the form.
  2. Frontend sends `POST /api/pitches` with `IdeaInput` JSON.
  3. Backend creates `PitchRecord` (`status = "idle"`), schedules `run_stage1_and_stage2`, and returns `pitch_id`.
  4. Frontend opens SSE stream `GET /api/pitches/{pitch_id}/events`.
  5. Orchestrator runs Investor, Technical, and User agents in parallel (Stage 1), emitting `stage1_started` and `stage1_complete`.
  6. Orchestrator runs Board Chair initial synthesis (Stage 2), emitting `stage2_started` and `stage2_complete` with `status = "awaiting_challenge"`.
- **Postconditions:** User views Stage 1 specialist cards and Stage 2 Initial Synthesis; **"Challenge My Idea"** action is enabled.

#### UC-02: Trigger "Challenge My Idea" & Generate Deliverables
- **Primary Actor:** Entrepreneur / Evaluator
- **Preconditions:** `PitchRecord.status == "awaiting_challenge"`.
- **Main Flow:**
  1. User clicks **"Challenge My Idea"**.
  2. Frontend sends `POST /api/pitches/{pitch_id}/challenge`.
  3. Orchestrator runs Stage 3 (`generate_challenge_critiques`), emitting `stage3_started` and `stage3_complete`.
  4. Orchestrator runs Stage 4 (`generate_final_synthesis`), then generates `PitchContent`, `boardroom_report_md`, and `pitch_site_html`.
  5. Backend sets `status = "completed"` and emits `pipeline_completed`.
- **Alternative Flow (Invalid State):** If `status != "awaiting_challenge"`, backend returns `HTTP 400`.
- **Postconditions:** User can inspect critiques, refined verdict, preview the pitch site, and download both deliverables.

---

## 5. System Models (UML)

> **Note:** The following UML models are authored in Mermaid syntax for direct rendering in Markdown viewers and easy import/recreation in UML tools such as **Draw.io (diagrams.net)**, **StarUML**, or **Visual Paradigm**.

### 5.1 Use Case Diagram
```mermaid
flowchart LR
    User(["Entrepreneur / Evaluator"])
    Gemini(["Google Gemini API"])

    subgraph VentureLens["VentureLens Virtual Boardroom System"]
        UC1(["Load Sample Idea"])
        UC2(["Submit Venture Idea"])
        UC3(["Monitor Live Agent Progress (SSE)"])
        UC4(["Review Stage 1 & Initial Synthesis"])
        UC5(["Trigger 'Challenge My Idea'"])
        UC6(["Inspect Refined Analysis & MVP"])
        UC7(["Export Boardroom Report (.md)"])
        UC8(["Preview & Export Pitch Site (.html)"])
        UC9(["Run Parallel Specialist Analysis"])
        UC10(["Fallback to Deterministic Mock"])
    end

    User --> UC1
    User --> UC2
    User --> UC3
    User --> UC4
    User --> UC5
    User --> UC6
    User --> UC7
    User --> UC8

    UC2 -.->|includes| UC9
    UC9 --> Gemini
    UC9 -.->|extends on failure| UC10
```

### 5.2 Domain & Class Diagram
```mermaid
classDiagram
    class IdeaInput {
        +str name
        +str description
        +str problem
        +str target_users
        +str proposed_solution
    }

    class PitchRecord {
        +str id
        +str created_at
        +PipelineStatus status
        +Optional~str~ boardroom_report_md
        +Optional~str~ pitch_site_html
        +Optional~str~ error
    }

    class SpecialistOutputs {
        +Optional~InvestorAnalysis~ investor
        +Optional~TechnicalAnalysis~ technical
        +Optional~UserAnalysis~ user
    }

    class InvestorAnalysis {
        +Literal perspective = "investor"
        +str market_opportunity
        +List~str~ revenue_models
        +str competitive_differentiation
        +List~str~ commercial_risks
        +List~str~ recommendations
        +str verdict
    }

    class TechnicalAnalysis {
        +Literal perspective = "technical"
        +str feasibility_assessment
        +List~str~ recommended_stack
        +str architecture_overview
        +List~str~ mvp_scope
        +List~str~ technical_risks
        +str verdict
    }

    class UserAnalysis {
        +Literal perspective = "user"
        +List~str~ target_personas
        +List~str~ core_pain_points
        +str user_value_proposition
        +List~str~ adoption_barriers
        +List~str~ key_user_features
        +str verdict
    }

    class InitialSynthesis {
        +str executive_summary
        +List~str~ key_agreements
        +List~str~ conflicting_perspectives
        +List~str~ cross_dependencies
    }

    class ChallengeAnalysis {
        +List~CritiqueItem~ critiques
    }

    class CritiqueItem {
        +Literal source_agent
        +Literal target_agent
        +str challenged_claim
        +str concern
        +str suggested_pivot
    }

    class RefinedAnalysis {
        +List~str~ synthesized_strengths
        +List~str~ critical_risks
        +List~str~ trade_offs_made
        +List~str~ refined_recommendations
        +List~str~ actionable_mvp
        +str final_chair_verdict
    }

    class PitchContent {
        +str headline
        +str tagline
        +str problem_statement
        +str solution_overview
        +List~str~ target_audiences
        +List~PitchFeature~ key_features
        +str business_model
        +str call_to_action
    }

    class PitchFeature {
        +str title
        +str description
    }

    class LLMProvider {
        <<interface>>
        +generate_investor_analysis(idea) InvestorAnalysis
        +generate_technical_analysis(idea) TechnicalAnalysis
        +generate_user_analysis(idea) UserAnalysis
        +generate_initial_synthesis(idea, stage1) InitialSynthesis
        +generate_challenge_critiques(idea, stage1, stage2) ChallengeAnalysis
        +generate_final_synthesis(idea, stage1, stage2, stage3) RefinedAnalysis
        +generate_pitch_content(idea, refined) PitchContent
    }

    class MockProvider
    class GeminiProvider

    PitchRecord *-- IdeaInput : contains
    PitchRecord *-- SpecialistOutputs : stage1_specialists
    PitchRecord *-- InitialSynthesis : stage2_initial_synthesis
    PitchRecord *-- ChallengeAnalysis : stage3_challenge
    PitchRecord *-- RefinedAnalysis : stage4_refined_analysis
    PitchRecord *-- PitchContent : pitch_content

    SpecialistOutputs o-- InvestorAnalysis
    SpecialistOutputs o-- TechnicalAnalysis
    SpecialistOutputs o-- UserAnalysis
    ChallengeAnalysis *-- CritiqueItem
    PitchContent *-- PitchFeature

    LLMProvider <|.. MockProvider : implements
    LLMProvider <|.. GeminiProvider : implements
```

### 5.3 Sequence Diagram (End-to-End Evaluation Pipeline)
```mermaid
sequenceDiagram
    actor User
    participant UI as React SPA
    participant API as FastAPI (main.py)
    participant Orch as Orchestrator
    participant LLM as LLMProvider (Gemini/Mock)
    participant Deliv as Deliverables Engine

    User->>UI: Fill IdeaForm & Click Submit
    UI->>API: POST /api/pitches (IdeaInput)
    API->>Orch: create_pitch(idea)
    API-->>UI: 200 OK (PitchRecord, status="idle")
    API->>Orch: BackgroundTask: run_stage1_and_stage2(pitch_id)
    UI->>API: GET /api/pitches/{id}/events (SSE)

    Orch-->>UI: SSE: stage1_started
    par Parallel Specialist Execution
        Orch->>LLM: generate_investor_analysis(idea)
        Orch->>LLM: generate_technical_analysis(idea)
        Orch->>LLM: generate_user_analysis(idea)
    end
    LLM-->>Orch: Investor, Technical, User Outputs
    Orch-->>UI: SSE: stage1_complete

    Orch-->>UI: SSE: stage2_started
    Orch->>LLM: generate_initial_synthesis(idea, stage1)
    LLM-->>Orch: InitialSynthesis
    Orch-->>UI: SSE: stage2_complete (awaiting_challenge)

    User->>UI: Click "Challenge My Idea"
    UI->>API: POST /api/pitches/{id}/challenge
    API->>Orch: BackgroundTask: run_challenge_and_deliverables(pitch_id)
    API-->>UI: 200 OK

    Orch-->>UI: SSE: stage3_started
    Orch->>LLM: generate_challenge_critiques(idea, stage1, stage2)
    LLM-->>Orch: ChallengeAnalysis
    Orch-->>UI: SSE: stage3_complete

    Orch-->>UI: SSE: stage4_started
    Orch->>LLM: generate_final_synthesis(...)
    LLM-->>Orch: RefinedAnalysis
    Orch->>LLM: generate_pitch_content(idea, refined)
    LLM-->>Orch: PitchContent
    Orch->>Deliv: generate_boardroom_report_markdown(record)
    Orch->>Deliv: generate_standalone_pitch_html(record)
    Orch-->>UI: SSE: pipeline_completed

    UI->>API: GET /api/pitches/{id}
    API-->>UI: Full PitchRecord
    User->>UI: View/Download Report (.md) & Pitch Site (.html)
```

### 5.4 State Machine Diagram (`PipelineStatus`)
```mermaid
stateDiagram-v2
    [*] --> idle : create_pitch()
    idle --> stage1_running : run_stage1_and_stage2()
    stage1_running --> stage1_complete : asyncio.gather() succeeds
    stage1_complete --> stage2_running : start initial synthesis
    stage2_running --> awaiting_challenge : initial synthesis complete

    awaiting_challenge --> stage3_running : POST /api/pitches/{id}/challenge
    stage3_running --> stage4_running : cross-critiques complete
    stage4_running --> completed : refined analysis & deliverables built

    stage1_running --> failed : unhandled exception
    stage2_running --> failed : unhandled exception
    stage3_running --> failed : unhandled exception
    stage4_running --> failed : unhandled exception

    completed --> [*]
    failed --> [*]
```

### 5.5 Component & Deployment Architecture Diagram
```mermaid
flowchart TB
    subgraph Client["Client Tier (Browser)"]
        SPA["React 18 + TypeScript + Tailwind SPA"]
    end

    subgraph Server["Server Tier (Python 3.11+ / FastAPI)"]
        API["main.py (REST & SSE Endpoints)"]
        Orch["orchestrator.py (State Machine & Pub/Sub)"]
        LLM["llm.py (MockProvider / GeminiProvider)"]
        Prompts["prompts.py (Agent System Instructions)"]
        Schemas["schemas.py (Pydantic v2 Models)"]
        Deliv["deliverables.py (Markdown & Jinja2 Compiler)"]
        Store[("In-Memory Store (PITCHES Dict)")]
    end

    subgraph External["External Services (Optional Live Mode)"]
        Gemini["Google Gemini API (google-genai)"]
    end

    SPA -- "REST JSON" --> API
    API -- "SSE (text/event-stream)" --> SPA
    API --> Orch
    Orch --> Store
    Orch --> LLM
    Orch --> Deliv
    LLM --> Prompts
    LLM --> Schemas
    LLM -. "HTTPS (LLM_MODE=live)" .-> Gemini
```

---

## 6. Data Dictionary & Schema Specifications

All request, response, and internal state models are enforced in `backend/app/schemas.py`:

| Entity | Field | Type & Constraints | Description |
|---|---|---|---|
| `IdeaInput` | `name` | `str`, min 2, max 100 | Venture or product name |
| `IdeaInput` | `description` | `str`, min 10, max 2000 | High-level concept summary |
| `IdeaInput` | `problem` | `str`, min 10, max 1500 | Core problem addressed |
| `IdeaInput` | `target_users` | `str`, min 5, max 1000 | Intended user/customer segment |
| `IdeaInput` | `proposed_solution` | `str`, min 10, max 2000 | Proposed product/service solution |
| `CritiqueItem` | `source_agent` | `"investor" \| "technical" \| "user"` | Challenging specialist agent |
| `CritiqueItem` | `target_agent` | `"investor" \| "technical" \| "user"` | Challenged specialist agent |
| `PitchRecord` | `id` | `str` (UUID v4) | Unique session identifier |
| `PitchRecord` | `status` | `PipelineStatus` enum (9 states) | Current pipeline execution state |
| `PitchRecord` | `boardroom_report_md` | `Optional[str]` | Compiled Markdown boardroom report |
| `PitchRecord` | `pitch_site_html` | `Optional[str]` | Standalone HTML pitch website |

---

## 7. Non-Functional Requirements

### 7.1 Performance & Concurrency (`NFR-01`)
- Stage 1 specialist calls must execute concurrently via `asyncio.gather` rather than sequentially, reducing Stage 1 latency to the slowest single specialist call.
- SSE events must be dispatched immediately upon state transitions via `asyncio.Queue` without polling delays.

### 7.2 Reliability & Fault Tolerance (`NFR-02`)
- In `live` mode, transient Gemini API failures (timeouts, rate limits, malformed JSON) must trigger a retry and, upon repeated failure, automatically fall back to `MockProvider` so the pipeline never crashes mid-demo.
- In `mock` mode, 100% of pipeline stages must execute with zero external network connectivity.

### 7.3 Security & Secret Management (`NFR-03`)
- `GEMINI_API_KEY` must remain strictly server-side in `backend/.env` (excluded from Git via `.gitignore`) and never be exposed to the client bundle.
- Jinja2 autoescaping must be enabled when rendering `pitch_site.html` to prevent Cross-Site Scripting (XSS) from user-supplied venture text.

### 7.4 Portability & Maintainability (`NFR-04`)
- The system must run on standard Python 3.11+ and Node.js 18+ without requiring Docker or external database servers.
- The exported `.html` pitch website must be self-contained with zero external CDN dependencies.

---

## 8. Requirements Traceability Matrix (RTM)

| Req ID | Use Case | Backend Module / Endpoint | Frontend Component |
|---|---|---|---|
| `FR-01` | `UC-01` | `schemas.py` (`IdeaInput`), `POST /api/pitches` | `IdeaForm.tsx` |
| `FR-02` | `UC-01` | `main.py` (`GET /api/samples`) | `IdeaForm.tsx` |
| `FR-03` | `UC-01` | `orchestrator.py` (`run_stage1_and_stage2`), `llm.py` | `Stage1Findings.tsx` |
| `FR-04` | `UC-01` | `orchestrator.py`, `llm.py` (`generate_initial_synthesis`) | `InitialSynthesisCard.tsx` |
| `FR-05` | `UC-01`, `UC-02` | `orchestrator.py` (`subscribe_events`), `GET /api/pitches/{id}/events` | `AgentStatusGrid.tsx`, `App.tsx` |
| `FR-06` | `UC-02` | `main.py` (`POST /api/pitches/{id}/challenge`) | `ChallengeSection.tsx` |
| `FR-07` | `UC-02` | `llm.py` (`generate_challenge_critiques`) | `ChallengeSection.tsx` |
| `FR-08` | `UC-02` | `llm.py` (`generate_final_synthesis`) | `RefinedAnalysisCard.tsx` |
| `FR-09` | `UC-02` | `deliverables.py`, `GET /api/pitches/{id}/report` | `DeliverablesHub.tsx` |
| `FR-10` | `UC-02` | `deliverables.py`, `pitch_site.html`, `GET /api/pitches/{id}/site` | `DeliverablesHub.tsx` |
| `FR-11` | `UC-01`, `UC-02` | `llm.py` (`MockProvider`), `config.py` | `Header.tsx` |
| `FR-12` | `UC-01`, `UC-02` | `llm.py` (`GeminiProvider`), `config.py` | `Header.tsx` |
