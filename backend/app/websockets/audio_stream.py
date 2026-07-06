"""WebSocket endpoint that bridges browser mic audio to Deepgram live
transcription and relays transcript events back to the frontend in real
time. Persists only final transcript segments — interim results are
relayed for live UI feedback but never written to the DB.

State transitions past RECORDING (transcribing/extracting/finalizing) are
driven by explicit REST calls (see api/v1/endpoints/consultations.py), not
by this socket closing — a dropped connection shouldn't silently trigger an
expensive OpenAI extraction call. The client is expected to send raw audio
frames only (16kHz mono PCM16); it should call the REST "finish" endpoint
after closing this socket to advance the consultation.
"""

from __future__ import annotations

import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.db.session import SessionLocal
from app.models.consultation import ConsultationStatus
from app.models.transcript_segment import Speaker
from app.schemas.transcript import TranscriptEvent
from app.services.consultation_service import ConsultationService
from app.services.deepgram_service import DeepgramTranscriptionSession, TranscriptChunk

logger = logging.getLogger(__name__)

router = APIRouter()


class _SpeakerResolver:
    """Maps Deepgram's raw diarization channel ids to DOCTOR/PATIENT.

    Heuristic: the first distinct speaker heard in the session is assumed
    to be the doctor (who typically opens the consultation); the second
    distinct speaker is the patient. Anything beyond that is UNKNOWN. This
    is a pragmatic default for a single shared microphone — doctors can
    correct misattributed segments in the review screen.
    """

    def __init__(self) -> None:
        self._order: list[int] = []

    def resolve(self, speaker_channel: int | None) -> Speaker:
        if speaker_channel is None:
            return Speaker.UNKNOWN
        if speaker_channel not in self._order:
            self._order.append(speaker_channel)
        index = self._order.index(speaker_channel)
        if index == 0:
            return Speaker.DOCTOR
        if index == 1:
            return Speaker.PATIENT
        return Speaker.UNKNOWN


@router.websocket("/consultations/{consultation_id}/audio")
async def consultation_audio_stream(websocket: WebSocket, consultation_id: str) -> None:
    await websocket.accept()

    db: Session = SessionLocal()
    settings = get_settings()
    consultation_service = ConsultationService(db, settings)

    try:
        consultation = consultation_service.get(consultation_id)
        if consultation is None:
            await websocket.close(code=4404, reason="Consultation not found")
            return

        if consultation.status not in (ConsultationStatus.CREATED, ConsultationStatus.RECORDING):
            await websocket.close(
                code=4409, reason=f"Consultation is {consultation.status.value}, not recordable"
            )
            return

        if consultation.status == ConsultationStatus.CREATED:
            consultation_service.start_recording(consultation)

        speaker_resolver = _SpeakerResolver()
        deepgram_session = DeepgramTranscriptionSession(settings)

        async def on_transcript(chunk: TranscriptChunk) -> None:
            speaker = speaker_resolver.resolve(chunk.speaker_channel)
            if chunk.is_final:
                consultation_service.append_transcript_chunk(consultation, chunk, speaker)
            event = TranscriptEvent(
                type="final" if chunk.is_final else "interim",
                speaker=speaker,
                speaker_channel=chunk.speaker_channel,
                text=chunk.text,
                start_time=chunk.start_time,
                end_time=chunk.end_time,
            )
            await websocket.send_json(event.model_dump(mode="json"))

        async def on_error(message: str) -> None:
            logger.error("Deepgram session error for consultation %s: %s", consultation_id, message)

        await deepgram_session.start(on_transcript, on_error)

        chunks_received_from_client = 0
        try:
            while True:
                audio_chunk = await websocket.receive_bytes()
                chunks_received_from_client += 1
                await deepgram_session.send_audio(audio_chunk)
        except WebSocketDisconnect:
            logger.info(
                "Audio stream closed for consultation %s (%d audio chunks received from client)",
                consultation_id,
                chunks_received_from_client,
            )
        finally:
            await deepgram_session.finish()

    except Exception:
        logger.exception("Unexpected error in audio stream for consultation %s", consultation_id)
        raise
    finally:
        db.close()
