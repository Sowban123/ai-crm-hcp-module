# AI-First CRM HCP Interaction Module

This project delivers a production-structured HCP interaction logging module with two capture modes:

- Structured form entry for manual interaction logging
- Conversational AI entry that uses LangGraph plus Groq's `llama-3.1-8b-instant` to extract, enrich, and persist CRM-ready data

## Requirement Note

The original assignment PDF asks for Groq `gemma2-9b-it`. That model was decommissioned by Groq on October 8, 2025, so this implementation uses `llama-3.1-8b-instant`, which Groq recommends as the replacement. This keeps the project runnable on current Groq infrastructure while preserving the required LangGraph plus Groq architecture.

## Folder Structure

```text
.
|-- backend
|   |-- app
|   |   |-- ai
|   |   |   |-- graph_agent.py
|   |   |   |-- prompts.py
|   |   |   `-- tools.py
|   |   |-- api
|   |   |   `-- routes
|   |   |       |-- ai.py
|   |   |       `-- interactions.py
|   |   |-- core
|   |   |   |-- config.py
|   |   |   `-- database.py
|   |   |-- models
|   |   |   |-- hcp_profile.py
|   |   |   `-- interaction.py
|   |   |-- schemas
|   |   |   `-- interaction.py
|   |   |-- services
|   |   |   |-- crud.py
|   |   |   `-- llm_service.py
|   |   `-- main.py
|   `-- requirements.txt
|-- frontend
|   |-- src
|   |   |-- components
|   |   |   |-- ChatPanel.jsx
|   |   |   |-- InteractionForm.jsx
|   |   |   `-- InteractionList.jsx
|   |   |-- services
|   |   |   `-- api.js
|   |   |-- store
|   |   |   |-- chatSlice.js
|   |   |   `-- interactionSlice.js
|   |   |-- App.jsx
|   |   |-- main.jsx
|   |   |-- store.js
|   |   `-- styles.css
|   |-- index.html
|   |-- package.json
|   `-- vite.config.js
`-- README.md
```

## Backend Setup

1. Create a PostgreSQL database named `hcp_crm`.
2. Copy [backend/.env.example](/C:/Users/mohammedsowban/Documents/Codex/2026-04-22-files-mentioned-by-the-user-round/backend/.env.example) to `backend/.env`.
3. Fill in `DATABASE_URL` and `GROQ_API_KEY`.
   Set `GROQ_MODEL=llama-3.1-8b-instant` unless your Groq account exposes a newer assignment-approved replacement.
4. Install dependencies:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

5. Start the API:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The FastAPI app auto-creates the tables on startup.

If you already ran an earlier version of this project locally, recreate the `interactions` table or reset the `hcp_crm` database before starting this updated version, because the schema now includes additional fields aligned to the reference screen.

## Frontend Setup

1. Install dependencies:

```bash
cd frontend
npm install
```

2. Start the React app:

```bash
npm run dev
```

The UI expects the backend at `http://localhost:8000`.

## PostgreSQL Schema

### `hcp_profiles`

- `id`
- `hcp_name`
- `specialty`
- `organization`
- `notes`
- `created_at`
- `updated_at`

### `interactions`

- `id`
- `hcp_profile_id`
- `hcp_name`
- `interaction_type`
- `interaction_datetime`
- `attendees`
- `topics_discussed`
- `materials_shared`
- `samples_distributed`
- `sentiment`
- `outcomes`
- `follow_up_actions`
- `summary`
- `source`
- `created_at`
- `updated_at`

## API Endpoints

- `POST /interactions` creates a manual or AI-sourced interaction
- `PUT /interactions/{id}` updates an interaction
- `GET /interactions` returns all interactions sorted by most recent
- `POST /ai/chat` sends natural language into the LangGraph CRM assistant

## LangGraph Agent Design

The AI workflow is implemented in [backend/app/ai/graph_agent.py](/C:/Users/mohammedsowban/Documents/Codex/2026-04-22-files-mentioned-by-the-user-round/backend/app/ai/graph_agent.py) and [backend/app/ai/tools.py](/C:/Users/mohammedsowban/Documents/Codex/2026-04-22-files-mentioned-by-the-user-round/backend/app/ai/tools.py).

### Tools included

1. `LogInteractionTool`
   Extracts structured fields from raw interaction text, including attendees, topics discussed, materials, sentiment, outcomes, and follow-up actions, then stores the interaction in PostgreSQL.
2. `EditInteractionTool`
   Applies natural language instructions to an existing interaction and persists the updated fields.
3. `SentimentAnalysisTool`
   Uses the Groq LLM to classify interaction sentiment.
4. `FollowUpSuggestionTool`
   Generates actionable next steps for the sales representative.
5. `HCPInsightsTool`
   Pulls the most recent interactions for the same HCP to support context-aware replies.

### Agent Flow

1. The frontend sends a natural-language note to `POST /ai/chat`.
2. FastAPI calls the LangGraph ReAct agent with the CRM system prompt.
3. The agent decides which tool to call:
   - New interaction -> `LogInteractionTool`
   - Existing interaction update -> `EditInteractionTool`
   - Context lookup -> `HCPInsightsTool`
   - Sentiment or next-step support -> tool-assisted enrichment
4. Tool results are returned to the agent, which produces:
   - A conversational reply for the user
   - A normalized structured object for form autofill
   - Persisted data inside PostgreSQL

## Frontend Architecture

- `InteractionForm.jsx`
  Mirrors the reference screen with HCP name, type, date, time, attendees, topics discussed, materials, samples, sentiment, outcomes, follow-up actions, and summary.
- `ChatPanel.jsx`
  Accepts natural-language interaction notes and autofills the structured form using the AI response.
- `InteractionList.jsx`
  Shows saved interactions and supports quick editing.
- Redux Toolkit manages:
  - `interaction` state for the current form plus saved interactions
  - `chat` state for assistant conversation history

## Notes for Production Hardening

- Add Alembic migrations for managed schema evolution
- Add authentication/authorization before exposing the module to field users
- Add audit trails for AI-generated edits
- Add retries, tracing, and structured logging around LLM calls
- Add automated tests for API routes, reducers, and AI tool parsing
