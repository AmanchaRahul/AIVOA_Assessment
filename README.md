# QMS Customer Complaint Module

## API & FDF Quality Assurance Module with AIVOA Copilot

A full-stack web application for logging and managing customer complaints in pharmaceutical QMS (Quality Management System) for API (Active Pharmaceutical Ingredients) and FDF (Finished Dosage Forms) manufacturing.

### Features

- **AI-Powered Complaint Logging**: Natural language complaint processing via AIVOA Copilot
- **Document Extraction**: Upload PDF complaint reports for automatic data extraction
- **Edit via Chat**: Modify complaint fields using natural language corrections
- **AI Risk Assessment**: Automatic severity classification and next-action suggestions
- **Real-time Form Population**: AI responses automatically fill the complaint form

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend (React)                       │
│  ┌──────────────────────┐  ┌──────────────────────────────┐ │
│  │  Complaint Form       │  │  AIVOA Copilot Chat Panel    │ │
│  │  (Redux State)        │  │  (Redux Async Thunks)        │ │
│  └──────────────────────┘  └──────────────────────────────┘ │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP (axios)
┌──────────────────────────────▼──────────────────────────────┐
│                      Backend (FastAPI)                        │
│  ┌────────────────┐  ┌────────────────────────────────────┐ │
│  │  REST API       │  │  LangGraph AI Agent                │ │
│  │  (CRUD)         │  │  ├─ log_complaint tool             │ │
│  │                 │  │  ├─ edit_complaint tool             │ │
│  │                 │  │  └─ extract_document tool           │ │
│  └────────┬───────┘  └──────────────┬─────────────────────┘ │
│           │                          │                        │
│  ┌────────▼──────────────────────────▼─────────────────────┐ │
│  │              SQLAlchemy ORM + PostgreSQL                  │ │
│  └──────────────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────┘
                               │
                    ┌──────────▼──────────┐
                    │   Groq Cloud API     │
                    │ (llama-3.3-70b-versatile) │
                    └─────────────────────┘
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Redux Toolkit |
| Backend | Python FastAPI |
| AI Framework | LangGraph + LangChain |
| LLM | Groq (llama-3.3-70b-versatile) |
| Database | PostgreSQL |
| Font | Google Inter |

---

## Setup Instructions

### Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL (local or cloud)
- Groq API account (https://console.groq.com)

### 1. Clone and Configure

```bash
cd E:\kiro_ai\qms-complaint-module
```

Edit the `.env` file with your credentials:

```env
# PostgreSQL
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=qms_complaints
DATABASE_USER=your_postgres_user
DATABASE_PASSWORD=your_postgres_password

# Groq
GROQ_API_KEY=gsk_your_api_key_here
# gemma2-9b-it is deprecated, using llama-3.3-70b-versatile instead
GROQ_MODEL=llama-3.3-70b-versatile
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database (creates DB + tables)
python init_db.py

# Generate sample complaint PDF (optional - for document extraction demo)
pip install reportlab
python generate_sample_pdf.py

# Start the backend server
python main.py
```

Backend runs at: http://localhost:8000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

Frontend runs at: http://localhost:3000

---

## Usage Guide

### Tool 1: Log a New Complaint
Type a complaint description in the chat:
```
Apollo Pharmacy reported discolored capsules in Amoxicillin Capsules 500 mg. 
Batch number AMX240602. Manufacturing date March 2026. Expiry date February 2028. 
Please log this complaint.
```

### Tool 2: Edit a Complaint
After logging, type corrections:
```
Sorry, the batch number is BMX240602 and affected quantity is 48 capsules.
```

### Tool 3: Document Extraction
Click the 📎 (paperclip) button to upload a PDF complaint document. The AI will extract all fields automatically.

---

## Project Structure

```
qms-complaint-module/
├── .env                          # Environment variables (credentials)
├── README.md                     # This file
├── backend/
│   ├── main.py                   # FastAPI entry point
│   ├── requirements.txt          # Python dependencies
│   ├── init_db.py                # Database initialization script
│   ├── generate_sample_pdf.py    # Sample PDF generator
│   ├── sample_complaint.pdf      # Generated sample (after running script)
│   └── app/
│       ├── __init__.py
│       ├── database.py           # SQLAlchemy connection setup
│       ├── models.py             # Complaint ORM model
│       ├── schemas.py            # Pydantic validation schemas
│       ├── agent.py              # LangGraph AI agent (3 tools)
│       └── routes/
│           ├── __init__.py
│           ├── complaint_routes.py  # CRUD API endpoints
│           └── chat_routes.py       # Chat + upload endpoints
└── frontend/
    ├── package.json
    ├── public/
    │   └── index.html            # HTML template with Inter font
    └── src/
        ├── index.js              # React entry point
        ├── index.css             # Global styles
        ├── App.js                # Root component (layout)
        ├── App.css               # Layout styles
        ├── store/
        │   ├── store.js          # Redux store config
        │   ├── complaintSlice.js # Complaint form state
        │   └── chatSlice.js      # Chat messages state
        ├── services/
        │   └── api.js            # Axios API service
        └── components/
            ├── ComplaintForm.js   # Left panel form
            ├── ComplaintForm.css
            ├── ChatPanel.js       # Right panel chat
            └── ChatPanel.css
```

---

## What Was Built (Explanation)

Here's a complete breakdown of every piece of the code:

### Backend (Python FastAPI + LangGraph)

| File | Purpose | What It Does |
|------|---------|--------------|
| `main.py` | FastAPI entry point | Starts the server on port 8000, configures CORS (so React on :3000 can talk to it), imports all routes, and auto-creates database tables on startup using SQLAlchemy's `Base.metadata.create_all()`. |
| `app/database.py` | Database connection | Builds the PostgreSQL connection URL from `.env` variables, creates a SQLAlchemy engine (connection pool), and provides a `get_db()` dependency that gives each API request its own database session (auto-closed after the request). |
| `app/models.py` | ORM model (Complaint table) | Defines the `complaints` table with 17 columns matching the form fields: complaint_source, customer_name, product_name, product_strength, batch_lot_number, affected_quantity, manufacturing_date, expiry_date, originating_site_block, impacted_npm, complaint_category, complaint_description, structured_defect_summary, severity, suggested_next_action, initial_risk_assessment, status, created_at, updated_at. |
| `app/schemas.py` | Request/Response validation | Pydantic models that validate data flowing in/out of the API. `ComplaintCreate` for new complaints, `ComplaintUpdate` for edits (all fields optional), `ChatMessage` for user chat input, `ChatResponse` for AI responses containing both the text reply and structured complaint data. |
| `app/agent.py` | **LangGraph AI Agent (the brain)** | Implements the AIVOA Copilot using LangGraph state machine. Contains: (1) A system prompt defining the AI's role as a pharma QMS assistant, (2) Three tool functions (`log_complaint`, `edit_complaint`, `extract_document`) that return structured JSON, (3) A LangGraph graph with agent_node (calls LLM) → tool_node (executes tools) → routing logic. The agent decides which tool to use based on context — new complaint text triggers `log_complaint`, corrections trigger `edit_complaint`, uploaded documents trigger `extract_document`. |
| `app/routes/complaint_routes.py` | CRUD REST API | Standard Create/Read/Update/Delete endpoints for complaints. POST creates, GET lists/fetches, PUT updates (only fields sent), DELETE removes. The AI agent uses these internally to persist data. |
| `app/routes/chat_routes.py` | Chat + file upload endpoints | Two endpoints: (1) `POST /api/chat` — receives user message, loads existing complaint context if editing, runs LangGraph agent, saves result to DB, returns AI response + complaint data. (2) `POST /api/chat/upload` — receives PDF file, extracts text with PyPDF2, passes to agent with `is_document=True` flag, returns extracted data. |
| `init_db.py` | One-time setup script | Connects to PostgreSQL, creates the `qms_complaints` database if it doesn't exist, then creates the `complaints` table. Run once before starting the app. |
| `generate_sample_pdf.py` | Demo PDF generator | Uses ReportLab to create a realistic pharmaceutical complaint PDF from "Zenith Life Sciences" about foreign matter contamination in Metformin API. Used to test the document extraction feature. |

### Frontend (React + Redux)

| File | Purpose | What It Does |
|------|---------|--------------|
| `src/index.js` | React entry point | Bootstraps the React app, wraps it in Redux `<Provider>` so all components can access global state. |
| `src/App.js` | Root component | Establishes the two-panel CSS Grid layout — left panel (ComplaintForm) and right panel (ChatPanel). |
| `src/store/store.js` | Redux store config | Configures Redux Toolkit store with two slices: `complaint` (form state) and `chat` (messages state). Automatically enables Redux DevTools and thunk middleware. |
| `src/store/complaintSlice.js` | Complaint form state | Manages all 17 form fields in Redux state. Key actions: `setComplaintData(data)` bulk-updates fields when AI responds, `updateField({field, value})` updates one field, `resetComplaint()` clears the form. Status toggles between "Pending Triage" and "Ready to Commit". |
| `src/store/chatSlice.js` | Chat messages state | Manages the array of chat messages and loading state. Uses `createAsyncThunk` for API calls — `sendChatMessage` calls `/api/chat`, `uploadFile` calls `/api/chat/upload`. Handles pending (shows typing dots), fulfilled (adds AI message), and rejected (shows error) states. |
| `src/services/api.js` | HTTP client (Axios) | Centralizes all backend communication. `sendMessage(text, id)` posts to chat endpoint, `uploadDocument(file, id)` posts multipart form data. Single place to change base URL or add auth headers. |
| `src/components/ComplaintForm.js` | Left panel — the form | Renders all 5 sections of the complaint form. Fields are READ-ONLY (populated by AI, not typed manually). Uses `useSelector` to read Redux state. Status badge shows current triage state. "Commit to QMS Ledger" button is enabled only when status is "Ready to Commit". |
| `src/components/ChatPanel.js` | Right panel — AI chat | Chat interface with message bubbles (purple = user, white = AI), typing indicator, file upload (paperclip SVG icon), and send button. On send: dispatches async thunk → waits for response → updates chat AND dispatches `setComplaintData` to populate the form. |

### How the 3 AI Tools Work

1. **`log_complaint`** — User describes a complaint in natural language → LLM extracts all fields (source, customer, product, batch, dates, etc.) and generates a risk assessment (severity, next action, initial assessment) → returns JSON → frontend form auto-fills → status changes to "Ready to Commit"

2. **`edit_complaint`** — User says "batch number is actually X" → LLM identifies ONLY the fields that need changing → returns partial JSON with just those fields → backend merges with existing data (preserves unchanged fields) → frontend form updates selectively

3. **`extract_document`** — User uploads PDF → PyPDF2 extracts raw text → text is sent to LLM with instruction "extract complaint details from this document" → LLM parses all fields from unstructured document text → same flow as log_complaint

### LangGraph State Machine Flow

```
User Message
     │
     ▼
┌─────────────┐
│ Agent Node  │ ← LLM decides: "Should I use a tool?"
└──────┬──────┘
       │
   ┌───▼───┐
   │Route? │
   └───┬───┘
       │
  ┌────┴────┐
  │         │
  ▼         ▼
[TOOL]    [END] → Return response directly
  │
  ▼
┌──────────┐
│Tool Node │ → Executes log/edit/extract, returns JSON
└────┬─────┘
     │
     ▼
┌─────────────┐
│ Agent Node  │ ← LLM generates human-friendly response
└──────┬──────┘
       │
       ▼
     [END] → Return response + complaint_data
```

### Redux Data Flow

```
User types in ChatPanel
       │
       ▼
dispatch(addUserMessage(msg))  →  message appears in chat instantly
       │
       ▼
dispatch(sendChatMessage({message, complaintId}))  →  loading=true, dots show
       │
       ▼
API call: POST /api/chat  →  FastAPI  →  LangGraph  →  Groq LLM
       │
       ▼
Response: { response: "...", complaint_data: {...}, tool_used: "..." }
       │
       ├──→ chatSlice.fulfilled  →  AI message appears in chat
       │
       └──→ dispatch(setComplaintData(complaint_data))  →  form fields update
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat` | Send message to AI agent |
| POST | `/api/chat/upload` | Upload document for extraction |
| POST | `/api/complaints` | Create complaint |
| GET | `/api/complaints` | List all complaints |
| GET | `/api/complaints/{id}` | Get single complaint |
| PUT | `/api/complaints/{id}` | Update complaint |
| DELETE | `/api/complaints/{id}` | Delete complaint |
