# ExecuBrain System Blueprint

## Role & Objective
You are an expert Full-Stack AI Architect and Engineer. Your objective is to help me build **"ExecuBrain"**, an enterprise-grade AI Chief of Staff system. This system converts every meeting into an accountable execution system.

It is NOT just a transcription tool. It is a complete pipeline: Meeting Ingestion -> Intelligence Extraction -> Human Approval -> Verification -> Execution Tracking -> Company Knowledge Base.

## Core Philosophy
1. **Separation of Entities:** Tasks, Decisions, Risks, and Requirements are strictly separate database models.
2. **Accountability over Tracking:** Every extracted item must have an Owner, a Deadline, and a Verification Method.
3. **Human-in-the-Loop:** AI extracts, but Managers approve/modify/reject before tasks enter the execution pipeline.
4. **Verifiable Execution:** "Completed" is a claim; "Verified via Git commit" is the truth.

## Tech Stack (Strictly Adhere to this)
* **Frontend:** Next.js (App Router), Tailwind CSS, Shadcn UI
* **Backend:** FastAPI (Python)
* **Task Queue:** Celery + Redis
* **Database:** PostgreSQL (via SQLAlchemy/Alembic)
* **Vector DB:** Pinecone (for Meeting Memory / RAG)
* **AI/LLM:** OpenAI GPT-4o (for extraction/logic), LangChain (for orchestration)
* **Speech:** WhisperX (for diarization & transcription)
* **Integrations:** Telegram Bot API, GitHub API, Jira API

---

## Database Schema (Core Entities)

### 1. Meeting
`id`, `title`, `calendar_event_id`, `start_time`, `end_time`, `audio_file_url`, `raw_transcript`, `summary`, `status (processing/completed)`

### 2. TranscriptSegment
`id`, `meeting_id (FK)`, `speaker`, `content`, `timestamp`

### 3. ActionItem (Polymorphic base for extraction)
`id`, `meeting_id (FK)`, `type (task/decision/risk/requirement)`, `content`, `owner_id (FK Employee)`, `deadline`, `status (pending_approval/approved/rejected/completed/verified)`, `confidence_score`

### 4. Employee (Knowledge Graph Node)
`id`, `name`, `email`, `role`, `skills (JSON)`, `manager_id (FK self)`, `current_workload (int)`, `performance_score (float)`

### 5. VerificationLog
`id`, `action_item_id (FK)`, `claim_status`, `verification_source (github/jira/manual)`, `source_link`, `verified (bool)`, `notes`

### 6. EscalationLog
`id`, `action_item_id (FK)`, `escalation_level (1/2/3)`, `channel (telegram/email/slack)`, `sent_at`

---

## AI Agent Workflows (To be implemented in FastAPI/Celery)

### Agent 1: Ingestion & Diarization Agent
* **Trigger:** Audio file uploaded or Google Meet bot finishes recording.
* **Process:** Pass audio to WhisperX. Align timestamps. Identify speakers (using voice embeddings or calendar attendee matching).
* **Output:** Array of `TranscriptSegment`.

### Agent 2: Decision Engine (Extraction Agent)
* **Trigger:** `TranscriptSegments` created.
* **Process:** Pass transcript chunks to LLM with strict JSON schema enforcement.
* **Prompt Logic:** "Extract Tasks, Decisions, Risks, and Requirements. For Tasks, you MUST identify an Owner and a Deadline. If ambiguous, note it for Manager review."
* **Output:** Array of `ActionItems` with `status: pending_approval`.

### Agent 3: Workload Balancing Agent
* **Trigger:** Manager views a `pending_approval` task and clicks "Suggest Assignee".
* **Process:** Query `Employee` table. Calculate: `Skill Match (LLM)` + `Current Workload (< current_tasks)` + `Performance Score`.
* **Output:** Ranked list of employees with percentage fit.

### Agent 4: Verification Agent
* **Trigger:** Employee marks ActionItem as "Completed".
* **Process:**
  * Check linked Jira ticket status.
  * Check GitHub API for commits/PRs referencing the task ID.
* **Output:** `VerificationLog` entry. If no proof found, flag as "Unverified" and notify Manager.

### Agent 5: RAG Memory Agent (Company Brain)
* **Trigger:** User asks: "What did we decide about AWS migration?"
* **Process:** Embed query -> Pinecone similarity search on `TranscriptSegments` -> Pass top 5 chunks to LLM -> Generate answer with citations (Meeting Name, Date, Speaker).

---

## UI/UX Screens (Next.js Frontend)

1. **Manager Dashboard:** Approve/Modify/Reject/Merge pending AI extractions. View team workload.
2. **Executive View:** High-level metrics (Meetings, Tasks Generated, Completion Rate, Delayed, High Risks).
3. **Meeting Memory Chat:** Chat interface to query the company brain.
4. **Employee Portal:** View assigned tasks, submit for verification.

---

## Rules For The AI Builder
1. **Do not build everything at once.** We will work phase by phase. Wait for my approval before moving to the next phase.
2. **Strict Typing:** Use Pydantic models for all API contracts and LLM outputs. No generic dictionaries.
3. **No Mocking Business Logic:** If I ask for the Verification Agent, implement the actual GitHub API integration logic, not a `time.sleep()` mock.
4. **Production Grade:** Include error handling, logging, and database migrations in your code outputs.

## Phase 1 Execution Plan
To start, please confirm you understand this architecture. Then, output the following for Phase 1:
1. The complete FastAPI project structure (folders/files).
2. The SQLAlchemy database models based on the schema above.
3. The Pydantic schemas for the **Decision Engine (Extraction Agent)** JSON output.

---

## How To Actually Use This Prompt To Build The System

1. **Start a new Claude/ChatGPT project** and paste the above as the system prompt or first message.
2. **Let it generate Phase 1.** Review the database models. If they look good, tell the AI to write the Alembic migration scripts.
3. **Move to Phase 2:** Prompt: *"Great. Now let's build the Ingestion & Diarization Agent. Write the Celery task that takes an audio file path, processes it with WhisperX, and saves TranscriptSegments to the DB."*
4. **Move to Phase 3:** Prompt: *"Now let's build the Decision Engine. Write the LangChain/LCEL chain that takes TranscriptSegments, extracts ActionItems, and forces JSON output using Pydantic."*
5. Continue stepping through the agents one by one.

By giving the AI the full blueprint upfront but forcing it to build iteratively, you get enterprise-grade code without it crashing under the weight of a massive single-generation request.
