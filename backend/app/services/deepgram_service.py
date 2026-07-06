"""Wraps the Deepgram async live-transcription WebSocket client.

Keeps the Deepgram SDK surface out of the rest of the app: callers get a
small session object with `send_audio` / `finish`, and receive parsed
transcript chunks via an async callback — they never touch Deepgram SDK
types directly.
"""

from __future__ import annotations

import logging
from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from deepgram import (
    DeepgramClient,
    DeepgramClientOptions,
    LiveOptions,
    LiveResultResponse,
    LiveTranscriptionEvents,
)

from app.core.config import Settings

logger = logging.getLogger(__name__)


@dataclass
class TranscriptChunk:
    text: str
    is_final: bool
    start_time: float
    end_time: float
    speaker_channel: int | None  # raw Deepgram diarization speaker id, if diarize=True resolved one


OnTranscript = Callable[[TranscriptChunk], Awaitable[None]]
OnError = Callable[[str], Awaitable[None]]


class DeepgramTranscriptionSession:
    """One live transcription session, scoped to a single consultation's
    WebSocket connection. Not reusable across sessions."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = DeepgramClient(
            settings.DEEPGRAM_API_KEY,
            DeepgramClientOptions(options={"keepalive": "true"}),
        )
        self._connection = self._client.listen.asyncwebsocket.v("1")
        # Visible at INFO level regardless of DEBUG, so production logs still
        # show whether audio is actually reaching Deepgram and whether it's
        # sending anything back — without needing the SDK's verbose DEBUG logs.
        self._chunks_sent = 0
        self._bytes_sent = 0
        self._transcript_events_received = 0

    async def start(self, on_transcript: OnTranscript, on_error: OnError | None = None) -> None:
        async def _handle_transcript(_client, result: LiveResultResponse, **_kwargs) -> None:
            self._transcript_events_received += 1
            alternatives = result.channel.alternatives if result.channel else []
            if not alternatives:
                return
            alt = alternatives[0]
            text = alt.transcript.strip()
            if not text:
                return
            speaker_channel = alt.words[0].speaker if alt.words else None
            await on_transcript(
                TranscriptChunk(
                    text=text,
                    is_final=result.is_final,
                    start_time=result.start,
                    end_time=result.start + result.duration,
                    speaker_channel=speaker_channel,
                )
            )

        async def _handle_error(_client, error, **_kwargs) -> None:
            logger.error("Deepgram error: %s", error)
            if on_error:
                await on_error(str(error))

        self._connection.on(LiveTranscriptionEvents.Transcript, _handle_transcript)
        self._connection.on(LiveTranscriptionEvents.Error, _handle_error)

        options = LiveOptions(
            model=self._settings.DEEPGRAM_MODEL,
            language=self._settings.DEEPGRAM_LANGUAGE,
            smart_format=True,
            interim_results=True,
            diarize=True,
            punctuate=True,
            encoding="linear16",
            sample_rate=16000,
            channels=1,
        )
        started = await self._connection.start(options)
        if not started:
            raise RuntimeError("Failed to open Deepgram live transcription session")
        logger.info(
            "Deepgram session opened (model=%s, language=%s)",
            self._settings.DEEPGRAM_MODEL,
            self._settings.DEEPGRAM_LANGUAGE,
        )

    async def send_audio(self, chunk: bytes) -> None:
        self._chunks_sent += 1
        self._bytes_sent += len(chunk)
        await self._connection.send(chunk)

    async def finish(self) -> None:
        logger.info(
            "Deepgram session closing: %d audio chunks sent (%d bytes total), %d transcript events received",
            self._chunks_sent,
            self._bytes_sent,
            self._transcript_events_received,
        )
        await self._connection.finish()
