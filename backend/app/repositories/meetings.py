from sqlalchemy.orm import Session

from app.models.meeting import Meeting, MeetingStatus


def get_meeting_or_raise(db: Session, meeting_id: int) -> Meeting:
    meeting = db.get(Meeting, meeting_id)
    if meeting is None:
        raise ValueError(f"Meeting {meeting_id} does not exist")
    return meeting


def mark_meeting_processing(db: Session, meeting: Meeting) -> None:
    meeting.status = MeetingStatus.PROCESSING
    db.add(meeting)


def mark_meeting_completed(db: Session, meeting: Meeting, raw_transcript: str) -> None:
    meeting.status = MeetingStatus.COMPLETED
    meeting.raw_transcript = raw_transcript
    db.add(meeting)


def mark_meeting_failed(db: Session, meeting_id: int) -> None:
    meeting = db.get(Meeting, meeting_id)
    if meeting is not None:
        meeting.status = MeetingStatus.FAILED
        db.add(meeting)
        db.commit()

