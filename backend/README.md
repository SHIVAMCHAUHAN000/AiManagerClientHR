# ExecuBrain Backend

FastAPI backend for the ExecuBrain AI Chief of Staff system.

## Phase 1 Contents
- FastAPI application scaffold
- SQLAlchemy database models
- Typed Pydantic schemas for Decision Engine extraction output
- Alembic configuration scaffold
- Celery ingestion task scaffold for WhisperX audio transcription
- Decision Engine task for OpenAI/LangChain structured extraction

## Local Setup
1. Create a virtual environment.
2. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and set `DATABASE_URL`.
4. Start Postgres and Redis from the project root:
   ```powershell
   docker compose up -d postgres redis
   ```
5. Apply migrations:
   ```powershell
   alembic upgrade head
   ```
6. Run the app:
   ```powershell
   uvicorn app.main:app --reload
   ```
7. Run a Celery worker:
   ```powershell
   celery -A app.core.celery_app.celery_app worker --loglevel=INFO
   ```

## Ingestion Notes
- Set `HUGGINGFACE_TOKEN` to enable WhisperX speaker diarization.
- Leave `HUGGINGFACE_TOKEN` empty to run transcription and alignment without diarization.
- Use `WHISPERX_DEVICE=cuda` and an appropriate `WHISPERX_COMPUTE_TYPE` when running on a compatible GPU.
- Install FFmpeg and make it available on `PATH`; WhisperX/TorchCodec need it for audio decoding on Windows.

## Decision Engine Notes
- Set `OPENAI_API_KEY` in `.env`.
- `OPENAI_EXTRACTION_MODEL` defaults to `gpt-4o`.
- Queue extraction for a completed meeting:
  ```http
  POST /api/v1/meetings/{meeting_id}/extract-action-items
  ```
- The task replaces only `pending_approval` extracted items for that meeting. Manager-reviewed items are preserved.
