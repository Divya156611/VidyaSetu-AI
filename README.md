# 🎓 VidyaSetu AI

**AI-Powered Scholarship Discovery & Eligibility Assistant for Indian Students**

> *"Your Education Deserves Every Opportunity."*

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C)
![LangChain](https://img.shields.io/badge/Framework-LangChain-1C3C3C)
![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4?logo=google&logoColor=white)
![ChromaDB](https://img.shields.io/badge/Vector%20DB-ChromaDB-FF6F00)
![SQLAlchemy](https://img.shields.io/badge/Database-SQLite%20%7C%20PostgreSQL--Ready-0F172A)
![Tests](https://img.shields.io/badge/Pytest-14%20Passing-16A34A)

---

## 📑 Table of Contents

- [Project Overview](#project-overview)
- [Application Preview](#application-preview)
- [Project Highlights](#project-highlights)
- [Problem Statement and Solution](#problem-statement-and-solution)
- [Architecture Overview](#architecture-overview)
- [Core Engineering Principles](#core-engineering-principles)
- [Application Features and Pages](#application-features-and-pages)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Testing](#testing)
- [Deployment Guide](#deployment-guide)
- [Security and Privacy](#security-and-privacy)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)
- [Author and Contact](#author-and-contact)

---

<a id="project-overview"></a>
## 🌟 Project Overview

**VidyaSetu AI** is an AI-powered scholarship discovery, deterministic eligibility evaluation, and application tracking platform built for school, undergraduate, postgraduate, and technical students across India.

Instead of letting an LLM guess eligibility or invent scheme deadlines, VidyaSetu AI combines a **LangGraph multi-agent workflow**, **ChromaDB Retrieval-Augmented Generation (RAG)**, **PyMuPDF document ingestion**, and a **pure Python deterministic rules engine** backed by a 6-table **SQLAlchemy** relational database inside a clean **Streamlit** SaaS interface.

---

<a id="application-preview"></a>
## 🖼️ Application Preview


## Application Screenshots

### 1. Home Dashboard
![Home Dashboard](screenshots/home-dashboard.png)

### 2. Scholarship Discovery
![Scholarship Discovery](screenshots/scholarship-discovery.png)

### 3. Student Profile
![Student Profile](screenshots/student-profile.png)

### 4. Scholarship Details
![Scholarship Details](screenshots/scholarship-details.png)

### 5. AI Eligibility Assistant
![AI Eligibility Assistant](screenshots/ai-assistant.png)

### 6. Application Tracker
![Application Tracker](screenshots/application-tracker.png)


| Screen | Expected File | What It Demonstrates | Status |
| :--- | :--- | :--- | :--- |
| **1. Home Dashboard** | `screenshots/home-dashboard.png` | Hero CTA, live KPI strip, capability cards, recent schemes, portal announcements | Pending capture |
| **2. Scholarship Discovery** | `screenshots/scholarship-discovery.png` | Multi-filter Pandas search with 3-tier deterministic eligibility badges | Pending capture |
| **3. Student Profile** | `screenshots/student-profile.png` | 3-step consent-first profile wizard, completeness meter, Edit/Clear controls | Pending capture |
| **4. Scholarship Details** | `screenshots/scholarship-details.png` | Scheme requirements strip, citations, and `"Check My Eligibility"` breakdown | Pending capture |
| **5. AI Eligibility Assistant** | `screenshots/ai-assistant.png` | LangGraph agent trace strip, tool calls, ChromaDB evidence, and official sources | Pending capture |
| **6. Application Tracker** | `screenshots/application-tracker.png` | Application status workflow, deadline overview, and document readiness progress | Pending capture |

<details>
<summary>📋 Ready-to-enable GitHub Gallery Snippet (uncomment in README.md after adding PNGs to screenshots/)</summary>

```markdown
<table>
  <tr>
    <td align="center"><strong>Home Dashboard</strong><br><img src="screenshots/home-dashboard.png" alt="Home Dashboard" width="420"/></td>
    <td align="center"><strong>Scholarship Discovery</strong><br><img src="screenshots/scholarship-discovery.png" alt="Scholarship Discovery" width="420"/></td>
  </tr>
  <tr>
    <td align="center"><strong>Student Profile</strong><br><img src="screenshots/student-profile.png" alt="Student Profile" width="420"/></td>
    <td align="center"><strong>Scholarship Details</strong><br><img src="screenshots/scholarship-details.png" alt="Scholarship Details" width="420"/></td>
  </tr>
  <tr>
    <td align="center"><strong>AI Eligibility Assistant</strong><br><img src="screenshots/ai-assistant.png" alt="AI Eligibility Assistant" width="420"/></td>
    <td align="center"><strong>Application Tracker</strong><br><img src="screenshots/application-tracker.png" alt="Application Tracker" width="420"/></td>
  </tr>
</table>
```

</details>

---

<a id="project-highlights"></a>
## ✨ Project Highlights

- **Multi-Agent Orchestration with LangGraph:** Stateful `StateGraph` (`AgentState`) coordinating a Supervisor and three specialized agents (`Search`, `Eligibility`, `Document Assistant`) plus a `RAG Knowledge Assistant` node.
- **Structured Supervisor Routing:** Uses `ChatGoogleGenerativeAI.with_structured_output(SupervisorRoute)` with Pydantic validation when Gemini is configured, with a deterministic classifier fallback when offline or unconfigured.
- **LangChain `@tool` Execution:** Agents execute bound LangChain tools (`search_scholarships_tool`, `check_eligibility_tool`, `retrieve_rag_guidelines_tool`, `get_document_checklist_tool`) and log every invoked tool in `tool_calls_executed`.
- **Conversational Follow-up Memory:** Tracks `chat_history` and `last_scholarship_id` across turns so follow-up questions resolve naturally.
- **ChromaDB RAG & PyMuPDF Ingestion:** Indexes verified scheme records and user-uploaded official notification PDFs into ChromaDB with page numbers, similarity scores, and source URLs.
- **Deterministic Python Eligibility Engine:** Strictly evaluates income ceilings, academic percentage, state/domicile, education level, category, gender, age, and disability status in Python—never overridden by the LLM.
- **Gemini-Powered Grounded Explanations:** Uses Google Gemini to explain deterministic results and retrieved excerpts in clear, student-friendly language, automatically falling back to deterministic + local RAG mode if an API call fails or times out.
- **End-to-End Profile & Application Tracking:** Consent-first 3-step student profile, bookmarking, deadline tracking, personal notes, and per-document readiness checklists.

---

<a id="problem-statement-and-solution"></a>
## 🎯 Problem Statement and Solution

### The Problem
Students across India frequently miss government and statutory scholarships because:
1. Schemes are scattered across central (`scholarships.gov.in`, `education.gov.in`, `ugc.gov.in`, `aicte-india.org`) and state portals.
2. Eligibility rules (income limits, board percentiles, domicile, category, course type) are buried in dense PDFs.
3. Students do not know which certificates are missing until application windows are nearly closed.
4. Generic AI chatbots often hallucinate scheme names, benefit amounts, or deadlines.

### The VidyaSetu AI Solution
VidyaSetu AI unifies verified scheme records, deterministic eligibility verification, official PDF retrieval, and personal application tracking into one workspace—giving students exact eligibility labels (`Eligible`, `Possibly Eligible — More Information Required`, `Not Eligible`) backed by official portal citations.

---

<a id="architecture-overview"></a>
## 🏗️ Architecture Overview

```mermaid
flowchart TD
    Student(["Student User"]) --> UI["Streamlit SaaS UI (6 Pages)"]
    UI --> Sup["LangGraph Supervisor Node (Structured Routing + Memory)"]
    Sup --> Search["Agent 1: Scholarship Search Agent"]

    Search --> Pandas["search_scholarships_tool (Pandas Filtering)"]
    Search --> Chroma["retrieve_rag_guidelines_tool (ChromaDB Semantic Retrieval)"]
    Chroma --> PDF["PyMuPDF PDF Ingestion + Chunking"]

    Search -->|intent: eligibility| Elig["Agent 2: Eligibility Agent"]
    Search -->|intent: documents| Docs["Agent 3: Document Assistant Agent"]
    Search -->|intent: search or general_qa| QA["RAG Knowledge Assistant Node"]

    Elig --> Rules["check_eligibility_tool (Deterministic Python Rules)"]
    Docs --> DBTool["get_document_checklist_tool (SQLAlchemy DB)"]
    Elig --> Gemini["Google Gemini API (Grounded Explanation + Fallback)"]
    QA --> Gemini

    Rules --> Resp["Validated Pydantic AssistantResponse + Agent Trace"]
    DBTool --> Resp
    Gemini --> Resp
    Resp --> UI
```

### How the Multi-Agent Workflow Communicates
1. **Supervisor (`agents/graph.py`):** Receives `user_query`, `chat_history`, `selected_scholarship_id`, and `last_scholarship_id` in `AgentState`, classifies intent into `search`, `eligibility`, `documents`, or `general_qa`, and routes execution.
2. **Agent 1 — Scholarship Search Agent (`agents/search_agent.py`):** Resolves explicit or follow-up scheme references, runs `search_scholarships_tool` (Pandas) and `retrieve_rag_guidelines_tool` (ChromaDB), and populates `matched_scholarships` and `retrieved_chunks`.
3. **Agent 2 — Eligibility Agent (`agents/eligibility_agent.py`):** Invokes `check_eligibility_tool` (`engine/eligibility.py`) for deterministic classification and calls Gemini strictly to explain matched, unmet, and missing criteria.
4. **Agent 3 — Document Assistant Agent (`agents/document_agent.py`):** Invokes `get_document_checklist_tool` to compare required documents against the student's SQLite checklist and explains the purpose of each document.
5. **RAG Knowledge Assistant (`rag_qa_node`):** Synthesizes search and guideline Q&A answers grounded in database records and ChromaDB excerpts with source citations.

---

<a id="core-engineering-principles"></a>
## ⚙️ Core Engineering Principles

1. **Deterministic Eligibility First:** All eligibility labels are computed strictly in Python ([engine/eligibility.py](engine/eligibility.py)). Gemini never makes or overrides the final eligibility decision.
2. **Never Mark Eligible When Data Is Missing:** If any scheme-required profile field (e.g., annual family income, domicile state, percentage, gender, or category) is missing, the engine enforces `Possibly Eligible — More Information Required`.
3. **Zero-Fabrication Guardrails:** Where live-cycle deadlines or revised financial rates require portal confirmation, VidyaSetu AI explicitly displays `"Verification required"` and links to official government/statutory URLs.
4. **Graceful API Degradation:** Configured with bounded request timeouts (`15s` for Gemini chat, `8s` for Gemini embeddings) and an automatic fallback to Verified Deterministic + Local RAG mode (`LocalHashingEmbeddingFunction`) if `GEMINI_API_KEY` is missing, offline, or returns an error.
5. **Clean Separation of Concerns:** UI (`ui/`), database ORM/CRUD (`database/`), deterministic rules (`engine/`), RAG (`rag/`), and agents (`agents/`) are cleanly decoupled.

---

<a id="application-features-and-pages"></a>
## 📱 Application Features and Pages

### Six Interactive Streamlit Pages

| Page | Module | Key Capabilities |
| :--- | :--- | :--- |
| **1. Home Dashboard** | `ui/pages/home.py` | Hero CTA (`Find My Scholarships`), live KPI tiles (catalog size, confirmed matches, profile strength, saved count), 4 feature cards, recently added schemes, and official portal announcements. |
| **2. Student Profile** | `ui/pages/profile.py` | 3-step consent-first wizard (Personal, Education, Eligibility & Consent), skippable optional fields, completeness progress bar, Edit Profile, and Clear Saved Profile. |
| **3. Find Scholarships** | `ui/pages/discover.py` | Keyword search + primary & advanced Pandas filters (State, Education Level, Course, Income, Category, Type, Status, Provider, Eligibility Match) and 3-tier eligibility badges. |
| **4. Scholarship Details** | `ui/pages/details.py` | Full scheme overview, requirement KPI strip, required documents with purposes, official & source URLs, last verified date, and `"Check My Eligibility"` breakdown. |
| **5. AI Eligibility Assistant** | `ui/pages/assistant.py` | Suggested question buttons, conversational chat with memory, LangGraph execution trace strip, tool-call log, ChromaDB evidence snippets, and PyMuPDF official PDF upload. |
| **6. Application Tracker** | `ui/pages/tracker.py` | Bookmark schemes, track deadlines, update status (`Planned`, `In Progress`, `Submitted (Self-Reported on Official Portal)` with confirmation checkbox), progress notes, and interactive document checklists. |

### Relational Database Schema (`database/models.py`)
Built with SQLAlchemy 2.0 ORM (SQLite locally, PostgreSQL-compatible via `DATABASE_URL`):
1. `students` — Personal, academic, eligibility attributes, and consent timestamp.
2. `scholarships` — Verified Indian schemes (`id`, provider, benefits, documents, deadlines, official/source URLs, `last_verified_date`).
3. `eligibility_criteria` — 1-to-1 structured rules (`min_percentage`, `max_annual_income_inr`, allowed states/levels/categories/genders, required fields).
4. `student_saved_scholarships` — Bookmarked scholarships per student.
5. `application_tracker` — Application status, target deadline, notes, and `portal_confirmed_by_student` flag.
6. `student_document_checklist` — Per-student, per-scholarship document readiness (`is_ready`) and document purpose.

---

<a id="technology-stack"></a>
## 🧰 Technology Stack

| Layer | Technologies Used |
| :--- | :--- |
| **Language** | Python |
| **Frontend UI** | Streamlit + custom EdTech SaaS CSS (`ui/styles.py`) |
| **Agent Orchestration** | LangGraph (`StateGraph`), LangChain (`@tool`, `langchain-core`) |
| **LLM & Embeddings** | Google Gemini API (`langchain-google-genai`) + deterministic local vector fallback |
| **RAG & PDF Processing** | ChromaDB (`chromadb`), PyMuPDF (`pymupdf`), `RecursiveCharacterTextSplitter` |
| **Data & Validation** | Pandas, Pydantic v2 |
| **Database** | SQLAlchemy 2.0 ORM (SQLite default, PostgreSQL-ready) |
| **Testing** | Pytest, Streamlit `AppTest` |

---

<a id="project-structure"></a>
## 📁 Project Structure

```text
VidyaSetu AI/
├── app.py                          # Main Streamlit entry point, DB seeding & sidebar router
├── pytest.ini                      # Pytest test discovery & options
├── requirements.txt                # Project Python dependencies
├── .env.example                    # Environment variable template (safe for Git)
├── .gitignore                      # Ignores .env, .venv/, *.db, chroma_db/, uploaded PDFs
├── .streamlit/
│   └── config.toml                 # Light theme colors & minimal toolbar config
├── config/
│   ├── __init__.py
│   └── settings.py                 # Dynamic env getters, paths, official portal metadata
├── data/
│   ├── .gitkeep
│   └── scholarships_seed.py        # 12 verified Indian scholarship schemes + criteria rules
├── database/
│   ├── __init__.py
│   ├── db.py                       # SQLAlchemy engine & transactional session context
│   ├── models.py                   # 6 relational ORM tables
│   ├── schemas.py                  # Pydantic StudentProfileInput + sensitive-data guard
│   └── repository.py               # Parameterized ORM CRUD separated from UI
├── engine/
│   ├── __init__.py
│   ├── eligibility.py              # Deterministic Python eligibility checker (Pydantic output)
│   └── search.py                   # Pandas filtering & eligibility-ranked sorting
├── rag/
│   ├── __init__.py
│   ├── pdf_loader.py               # PyMuPDF page extraction & LangChain text chunking
│   └── vector_store.py             # ChromaDB client, Gemini/local embeddings & retrieval
├── agents/
│   ├── __init__.py
│   ├── schemas.py                  # AgentState, SupervisorRoute, AssistantResponse, RAGCitation
│   ├── llm_client.py               # Gemini text & structured output client with timeouts
│   ├── tools.py                    # LangChain @tool wrappers over DB, engine & ChromaDB
│   ├── search_agent.py             # Agent 1: Scholarship Search Agent
│   ├── eligibility_agent.py        # Agent 2: Deterministic Eligibility + Explanation Agent
│   ├── document_agent.py           # Agent 3: Document Assistant Agent
│   └── graph.py                    # Supervisor & compiled LangGraph StateGraph workflow
├── ui/
│   ├── __init__.py
│   ├── styles.py                   # Notion/Linear-inspired SaaS CSS design system
│   ├── components.py               # HTML-escaped KPI tiles, cards & agent trace strips
│   └── pages/
│       ├── __init__.py
│       ├── home.py                 # Page 1: Home Dashboard
│       ├── profile.py              # Page 2: Student Profile
│       ├── discover.py             # Page 3: Find Scholarships
│       ├── details.py              # Page 4: Scholarship Details
│       ├── assistant.py            # Page 5: AI Eligibility Assistant
│       └── tracker.py              # Page 6: Application Tracker
├── screenshots/
│   └── .gitkeep                    # Folder for UI screenshots
└── tests/
    ├── __init__.py
    ├── test_phase1.py              # Metadata, HTTPS portal URLs & Home navigation
    ├── test_database_and_profile.py# Consent, sensitive-input guard, DB CRUD & tracker
    ├── test_eligibility_and_search.py # Deterministic rules & Pandas filtering
    ├── test_rag_and_agents.py      # ChromaDB, PyMuPDF, @tools, LangGraph routing & memory
    └── test_ui_end_to_end.py       # Streamlit AppTest across all 6 pages
```

---

<a id="installation-and-setup"></a>
## 🛠️ Installation and Setup

### Prerequisites
- Python 3.11+ installed
- Git (optional, for cloning)
- A Google Gemini API key (optional—the app also runs in Deterministic + Local RAG mode without a key)

### Setup Commands

**Windows (PowerShell):**
```powershell
git clone https://github.com/Divya156611/VidyaSetu-AI.git
cd "VidyaSetu AI"

python -m venv .venv
.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
Copy-Item .env.example .env
```

**macOS / Linux:**
```bash
git clone https://github.com/Divya156611/VidyaSetu-AI.git
cd "VidyaSetu AI"

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
```

---

<a id="environment-configuration"></a>
## 🔐 Environment Configuration

Edit your local `.env` file (created from `.env.example`, never committed to Git):

```env
GEMINI_API_KEY=your_google_gemini_api_key_here
GEMINI_MODEL=gemini-2.5-flash
GEMINI_EMBEDDING_MODEL=models/text-embedding-004
DATABASE_URL=sqlite:///data/vidyasetu.db
CHROMA_PERSIST_DIR=data/chroma_db
APP_ENV=development
```

- Leave `GEMINI_API_KEY` empty or as the placeholder to run offline in **Verified Deterministic + Local RAG Mode**.
- `config/settings.py` reads process environment variables first (`override=False`), so cloud secrets automatically take precedence over `.env`.

---

<a id="running-the-application"></a>
## 🚀 Running the Application

With your virtual environment activated:

```bash
streamlit run app.py
```

By default, Streamlit opens the application at `http://localhost:8501`. On first startup, `bootstrap_application_data()` in `app.py` automatically creates `data/vidyasetu.db` and seeds the 12 verified scholarship schemes.

---

<a id="testing"></a>
## 🧪 Testing

The project includes an automated `pytest` suite (`14 tests` across 5 test modules) configured via `pytest.ini`.

Run the full test suite:

```bash
pytest -v
```

### Verified Test Coverage (14 Passed)

| Test Module | Count | What Is Verified |
| :--- | :---: | :--- |
| `tests/test_phase1.py` | 4 | App metadata, HTTPS official portal URLs, `"Verification required"` guardrails, Home CTA navigation |
| `tests/test_database_and_profile.py` | 2 | Mandatory consent validation, Aadhaar/bank input rejection, SQLite CRUD, tracker submission confirmation guard, checklist toggling |
| `tests/test_eligibility_and_search.py` | 4 | Missing-info safety rule (`Possibly Eligible`), eligible & ineligible cases, Pandas multi-attribute filtering |
| `tests/test_rag_and_agents.py` | 3 | ChromaDB catalog seeding, PyMuPDF PDF ingestion & retrieval, LangChain `@tool` execution, LangGraph Supervisor routing & multi-turn memory |
| `tests/test_ui_end_to_end.py` | 1 | Streamlit `AppTest` navigation across all 6 pages, `"Check My Eligibility"`, and AI Assistant quick-question execution |

---

<a id="deployment-guide"></a>
## ☁️ Deployment Guide

### Deploying to Streamlit Community Cloud
1. Push your repository to GitHub (verify `.env`, `data/*.db`, and `data/chroma_db/` are excluded via `.gitignore`).
2. Sign in to [share.streamlit.io](https://share.streamlit.io/) and click **New app**.
3. Select your repository, branch, and set **Main file path** to `app.py`.
4. Open **App Settings → Secrets** and add your environment configuration in TOML format:
   ```toml
   GEMINI_API_KEY = "your_real_gemini_api_key"
   GEMINI_MODEL = "gemini-2.5-flash"
   GEMINI_EMBEDDING_MODEL = "models/text-embedding-004"
   APP_ENV = "production"
   ```
5. Click **Deploy**.

### Persistence & Common Deployment Issues

| Topic | Behavior & Recommended Solution |
| :--- | :--- |
| **SQLite Persistence** | Free cloud containers have ephemeral disks, so `data/vidyasetu.db` resets on reboot. For persistent storage, set `DATABASE_URL` in Secrets to a managed **PostgreSQL** URL (`postgresql+psycopg2://...`) and add `psycopg2-binary` to `requirements.txt`. |
| **ChromaDB Persistence** | `data/chroma_db/` re-seeds automatically from `VERIFIED_SCHOLARSHIPS` when empty, while user-uploaded PDFs reset on ephemeral container restarts unless backed by persistent volume storage. |
| **Gemini API Errors / Timeouts** | If `GEMINI_MODEL` is invalid, rate-limited, or times out (`504 DEADLINE_EXCEEDED`), VidyaSetu AI catches the error within 15s and falls back to Deterministic + Local RAG mode with a visible notice. Use `gemini-2.5-flash` for reliable low-latency responses. |
| **Embedding Model Mismatch** | Gemini (`vidyasetu_gemini_embeddings`) and local hashing (`vidyasetu_local_hashing`) use separate ChromaDB collections so vector dimensions never collide. |

---

<a id="security-and-privacy"></a>
## 🔒 Security and Privacy

- **Zero Sensitive ID Collection:** VidyaSetu AI never requests Aadhaar numbers, passwords, or bank account details. `StudentProfileInput` in `database/schemas.py` actively rejects accidental input matching Aadhaar/IFSC/account-number/password patterns.
- **Informed Consent:** Student profiles cannot be saved unless `consent_given=True` is explicitly checked after reviewing why eligibility fields are requested.
- **SQL Injection Prevention:** All database operations use parameterized SQLAlchemy ORM queries; no raw or LLM-generated SQL is ever executed.
- **XSS / HTML Escaping:** Dynamic content rendered in custom HTML cards (`ui/components.py`, `ui/pages/discover.py`, `app.py`) is sanitized with `html.escape()`.
- **No False Submission Claims:** Applications can only be marked as `Submitted (Self-Reported on Official Portal)` after the student explicitly confirms they submitted on the official government portal.

---

<a id="current-limitations"></a>
## ⚠️ Current Limitations

- **Curated Starter Catalog:** Currently seeds 12 verified Indian national, AICTE, UGC, Ministry, and state schemes rather than live-scraping external portals (which do not provide public APIs).
- **Periodic Deadline Verification Needed:** Because cycle-specific dates change annually across portals, deadlines default to `"Verification required"` until verified against official circulars or uploaded PDFs.
- **Single-User Local Profile:** Uses a single default `profile_key="default_student"` rather than multi-user authentication and login isolation.
- **Ephemeral Cloud Storage:** Default SQLite and local ChromaDB persistence depend on local disk unless upgraded to managed PostgreSQL and persistent cloud storage.
- **No Automated RAG Benchmark Yet:** Unit and integration tests verify retrieval and agent routing, but automated precision/recall/faithfulness scoring over a golden Q&A dataset is not yet implemented.

---

<a id="future-improvements"></a>
## 🗺️ Future Improvements

- **Expand the Verified Scholarship Knowledge Base:** Add more state-level portals and official scheme notification PDFs with structured verification dates.
- **Automated RAG & Agent Evaluation:** Build a golden evaluation harness measuring retrieval hit-rate, citation faithfulness, and Supervisor routing accuracy.
- **Multilingual Support:** Support Hindi and major regional Indian languages for wider student accessibility.
- **Multi-User Authentication:** Add user login and per-user row isolation for production multi-student deployments.
- **Verified Deadline Monitoring Alerts:** Add an admin/maintainer verification workflow to update active cycle dates and notify tracked users.

---

<a id="author-and-contact"></a>
## 👩‍💻 Author and Contact

**Divya Bisht**  
Computer Science Student | Aspiring GenAI & Agentic AI Developer

- **GitHub:** [https://github.com/Divya156611](https://github.com/Divya156611)
- **LinkedIn:** [https://www.linkedin.com/in/divya-bisht-72b769327/](https://www.linkedin.com/in/divya-bisht-72b769327/)
