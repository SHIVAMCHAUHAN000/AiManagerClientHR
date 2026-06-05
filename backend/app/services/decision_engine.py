from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.transcript_segment import TranscriptSegment
from app.schemas.extraction import ExtractionBatch


class DecisionEngineError(RuntimeError):
    pass


SYSTEM_PROMPT = """You are ExecuBrain's Decision Engine.

Extract only execution-relevant items from meeting transcripts:
- Tasks: work someone must do. A task must include an owner and deadline when the transcript provides them.
- Decisions: choices that were agreed or finalized.
- Risks: blockers, threats, dependencies, or uncertainty that could affect execution.
- Requirements: product, business, technical, compliance, or acceptance requirements.

Rules:
- Return only items supported by transcript evidence.
- Do not merge different entity types into one item.
- If owner or deadline is ambiguous, set the field to null, set needs_manager_review to true, and explain why.
- Use source_segment_ids to cite every transcript segment that supports each item.
- Keep evidence_quote short and directly copied from the transcript content.
- Every item starts in manager review downstream; do not mark anything approved.
"""


def extract_action_items_for_meeting(db: Session, meeting_id: int) -> ExtractionBatch:
    segments = (
        db.query(TranscriptSegment)
        .filter(TranscriptSegment.meeting_id == meeting_id)
        .order_by(TranscriptSegment.timestamp.asc())
        .all()
    )
    if not segments:
        raise DecisionEngineError(f"Meeting {meeting_id} has no transcript segments")

    return extract_action_items(meeting_id=meeting_id, segments=segments)


def extract_action_items(meeting_id: int, segments: list[TranscriptSegment]) -> ExtractionBatch:
    if not settings.openai_api_key:
        raise DecisionEngineError("OPENAI_API_KEY is required for Decision Engine extraction")

    try:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI
    except ImportError as exc:
        raise DecisionEngineError(
            "LangChain OpenAI dependencies are not installed. Run `pip install -r requirements.txt`."
        ) from exc

    transcript = _format_transcript(segments)
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", SYSTEM_PROMPT),
            (
                "user",
                "Meeting ID: {meeting_id}\n"
                "Transcript segment count: {segment_count}\n\n"
                "Transcript:\n{transcript}\n\n"
                "Extract tasks, decisions, risks, and requirements as a typed extraction batch.",
            ),
        ]
    )

    model = ChatOpenAI(
        model=settings.openai_extraction_model,
        temperature=0,
        api_key=settings.openai_api_key,
    )
    structured_model = model.with_structured_output(
        ExtractionBatch,
        method="json_schema",
        strict=True,
    )
    chain = prompt | structured_model
    result = chain.invoke(
        {
            "meeting_id": meeting_id,
            "segment_count": len(segments),
            "transcript": transcript,
        }
    )

    if not isinstance(result, ExtractionBatch):
        return ExtractionBatch.model_validate(result)
    return result


def _format_transcript(segments: list[TranscriptSegment]) -> str:
    lines = []
    for segment in segments:
        lines.append(
            f"[segment_id={segment.id} timestamp={segment.timestamp}] "
            f"{segment.speaker}: {segment.content}"
        )
    return "\n".join(lines)

