from __future__ import annotations

from pydantic import BaseModel, ConfigDict

from app.models.transcript_segment import Speaker


class TranscriptSegmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    speaker: Speaker
    speaker_channel: int | None = None
    text: str
    is_final: bool
    start_time: float
    end_time: float


class TranscriptEvent(BaseModel):
    """Pushed over the consultation WebSocket for each Deepgram transcript event."""

    type: str  # "interim" | "final"
    speaker: Speaker = Speaker.UNKNOWN
    speaker_channel: int | None = None
    text: str
    start_time: float
    end_time: float
