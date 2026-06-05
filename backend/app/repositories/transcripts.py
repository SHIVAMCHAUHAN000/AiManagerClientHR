from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.models.transcript_segment import TranscriptSegment
from app.schemas.transcript import TranscriptSegmentCreate


def replace_transcript_segments(
    db: Session,
    meeting_id: int,
    segments: list[TranscriptSegmentCreate],
) -> list[TranscriptSegment]:
    db.execute(delete(TranscriptSegment).where(TranscriptSegment.meeting_id == meeting_id))

    rows = [
        TranscriptSegment(
            meeting_id=meeting_id,
            speaker=segment.speaker,
            content=segment.content,
            timestamp=segment.timestamp,
        )
        for segment in sorted(segments, key=lambda item: item.timestamp)
    ]

    db.add_all(rows)
    db.flush()
    return rows

