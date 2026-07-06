"""Sends a consultation transcript to OpenAI and gets back structured
clinical data. Uses the Responses API's structured output (text_format) so
the response is guaranteed to match our schema rather than freeform text."""

from __future__ import annotations

import logging
from typing import Any

from openai import AsyncOpenAI

from app.core.config import Settings
from app.schemas.extraction import ExtractionResult

logger = logging.getLogger(__name__)

_SYSTEM_PROMPT = (
    "You are a clinical scribe assistant. You are given a transcript of a live "
    "doctor-patient consultation, which may be in English, Hindi, Hinglish, or a "
    "mix. Extract ONLY what was actually said — never infer a diagnosis, medicine, "
    "or test that wasn't explicitly mentioned. If a field has no supporting evidence "
    "in the transcript, leave it empty. Do not add explanations or disclaimers.\n\n"
    "Language: write every field in English, regardless of what language the "
    "transcript is in. Translate Hindi/Hinglish content accurately using standard "
    "clinical English terms — never leave Hindi/Devanagari text in the output. "
    "Medicine brand names (e.g. Dysprin, Pantoprazole) are proper nouns: keep them "
    "as spoken, don't translate them.\n\n"
    "Field guidance:\n"
    "- chief_complaints: what the patient says they came in for, in their own words "
    "(e.g. 'pain abdomen', 'fever for 3 days'). Distinct from symptoms below.\n"
    "- history_of_illness: past medical history, prior drugs, or allergies mentioned.\n"
    "- symptoms: specific symptoms discussed during the exam.\n"
    "- preventive_aspects: lifestyle, diet, or preventive advice the doctor gives.\n"
    "- medicines.name: ONLY the actual drug or brand name. Never put a dosing "
    "instruction here (e.g. if the doctor says 'Dysprin do lo' — 'take two Dysprin' "
    "— the name is 'Dysprin' and 'two tablets' goes in medicines.dosage, not a "
    "separate medicine entry).\n"
    "- vitals (BP, pulse, temperature, weight): these are almost never spoken aloud — "
    "they're read off equipment, not said in conversation. Only fill a vitals field "
    "if a specific number is explicitly stated in the transcript (e.g. doctor reads "
    "out 'BP is 120 over 80'); otherwise leave it empty. Do not guess or estimate."
)


class OpenAIExtractionService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def extract_clinical_data(self, transcript: str) -> tuple[ExtractionResult, dict[str, Any]]:
        """Returns the validated extraction plus the raw API response (for audit)."""

        response = await self._client.responses.parse(
            model=self._settings.OPENAI_MODEL,
            instructions=_SYSTEM_PROMPT,
            input=f"Consultation transcript:\n\n{transcript}",
            text_format=ExtractionResult,
            max_output_tokens=self._settings.OPENAI_MAX_TOKENS,
        )

        if response.output_parsed is None:
            logger.error("OpenAI response had no parsed output: %s", response)
            raise ValueError("OpenAI did not return a structured extraction")

        # Built by hand rather than response.model_dump(): the SDK's ParsedResponse
        # has a polymorphic `output` union (tool calls, refusals, ...) that doesn't
        # serialize cleanly against our custom text_format model — it works, but
        # spams PydanticSerializationUnexpectedValue warnings on every call. These
        # fields are what's actually useful for an audit trail anyway.
        raw_response = {
            "id": response.id,
            "model": response.model,
            "status": response.status,
            "usage": response.usage.model_dump(mode="json") if response.usage else None,
            "output_text": response.output_text,
        }
        return response.output_parsed, raw_response
