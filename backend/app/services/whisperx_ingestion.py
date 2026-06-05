from decimal import Decimal
from pathlib import Path
from typing import Any

from app.core.config import settings
from app.schemas.transcript import TranscriptSegmentCreate


class WhisperXIngestionError(RuntimeError):
    pass


def transcribe_audio(audio_file_path: str) -> tuple[list[TranscriptSegmentCreate], str, str | None, bool]:
    path = Path(audio_file_path)
    if not path.exists() or not path.is_file():
        raise WhisperXIngestionError(f"Audio file does not exist: {audio_file_path}")

    try:
        import torch
        import whisperx
    except ImportError as exc:
        raise WhisperXIngestionError(
            "WhisperX dependencies are not installed. Run `pip install -r requirements.txt`."
        ) from exc

    device = settings.whisperx_device
    compute_type = settings.whisperx_compute_type
    language = settings.whisperx_language or None

    model = whisperx.load_model(
        settings.whisperx_model,
        device,
        compute_type=compute_type,
        language=language,
    )
    audio = whisperx.load_audio(str(path))
    transcription = model.transcribe(audio, batch_size=16, language=language)

    detected_language = transcription.get("language") or language
    alignment_model, metadata = whisperx.load_align_model(
        language_code=detected_language,
        device=device,
    )
    aligned = whisperx.align(
        transcription["segments"],
        alignment_model,
        metadata,
        audio,
        device,
        return_char_alignments=False,
    )

    diarization_enabled = bool(settings.huggingface_token)
    result: dict[str, Any] = aligned
    if diarization_enabled:
        from whisperx.diarize import DiarizationPipeline

        diarize_model = DiarizationPipeline(token=settings.huggingface_token, device=device)
        diarize_segments = diarize_model(audio)
        result = whisperx.assign_word_speakers(diarize_segments, aligned)

    segments = _normalize_segments(result.get("segments", []))
    raw_transcript = "\n".join(f"{segment.speaker}: {segment.content}" for segment in segments)

    if device == "cuda":
        torch.cuda.empty_cache()

    return segments, raw_transcript, detected_language, diarization_enabled


def _normalize_segments(raw_segments: list[dict[str, Any]]) -> list[TranscriptSegmentCreate]:
    segments: list[TranscriptSegmentCreate] = []
    for index, raw_segment in enumerate(raw_segments, start=1):
        text = str(raw_segment.get("text") or "").strip()
        if not text:
            continue

        speaker = str(raw_segment.get("speaker") or f"Speaker {index}").strip()
        start = raw_segment.get("start", 0)

        segments.append(
            TranscriptSegmentCreate(
                speaker=speaker,
                content=text,
                timestamp=Decimal(str(start)),
            )
        )

    return segments
