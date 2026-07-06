# AI Medical Scribe — Architecture

## 1. System Overview

```
┌─────────────┐     mic audio (WS)     ┌──────────────────┐     audio chunks     ┌───────────┐
│   Frontend   │ ─────────────────────▶ │  FastAPI Backend  │ ───────────────────▶ │ Deepgram  │
│ React/Vite   │                        │                    │ ◀─────────────────── │  (STT)    │
│              │ ◀───────────────────── │  WebSocket Gateway │   partial/final       └───────────┘
│              │   live transcript (WS) │                    │   transcript events
└──────┬───────┘                        └─────────┬──────────┘
       │                                           │
       │ REST (finalize consultation)              │ on finalize: full transcript
       ▼                                           ▼
┌─────────────┐                          ┌──────────────────┐      structured extraction     ┌───────────┐
│  Prescription │ ◀────────────────────  │  Consultation      │ ──────────────────────────────▶│  OpenAI   │
│  PDF (download)│                        │  Service            │ ◀────────────────────────────── │  API      │
└─────────────┘                          └─────────┬──────────┘   symptoms/dx/meds/tests/follow-up└───────────┘
                                                     │
                                                     ▼
                                          ┌──────────────────┐
                                          │  MySQL             │
                                          │  (SQLAlchemy/     │
                                          │   Alembic)         │
                                          └──────────────────┘
```

## 2. Backend Layers (`backend/app/`)

| Layer | Path | Responsibility |
|---|---|---|
| **API** | `api/v1/endpoints/` | HTTP route handlers only — no business logic. Validates request/response with `schemas/`. |
| **WebSockets** | `websockets/` | Manages the live audio-in / transcript-out socket per consultation session. |
| **Services** | `services/` | Business logic + third-party integrations: `deepgram_service.py`, `openai_service.py`, `pdf_service.py`, `consultation_service.py`. Framework-agnostic — testable without FastAPI. |
| **Models** | `models/` | SQLAlchemy ORM tables (persistence shape). |
| **Schemas** | `schemas/` | Pydantic models (API request/response + validation shape). Kept separate from ORM models so the API contract can evolve independently of the DB schema. |
| **DB** | `db/` | Engine, session factory, declarative base, Alembic wiring. |
| **Core** | `core/` | Cross-cutting concerns: settings (`config.py`), logging, security. |

Dependency direction is one-way: `api → services → models/db`. Services never import from `api`; models never import from `services`.

## 3. Consultation State Machine

A consultation moves through explicit states, persisted on the `Consultation` row so it survives reconnects:

```
CREATED → RECORDING → TRANSCRIBING → EXTRACTING → REVIEW → FINALIZED
                                                       │
                                                       └─▶ (doctor edits extracted fields before finalizing)
```

- **CREATED** — consultation row created (patient + doctor linked), no audio yet.
- **RECORDING** — WebSocket audio stream open, Deepgram session active, transcript segments appended live.
- **TRANSCRIBING** — stream closed, waiting on any final Deepgram segments to settle.
- **EXTRACTING** — full transcript sent to OpenAI; structured fields being generated.
- **REVIEW** — extraction returned; doctor can edit symptoms/diagnosis/medicines/tests/follow-up before confirming.
- **FINALIZED** — doctor confirms; prescription PDF generated and consultation locked (immutable, audit-friendly).

## 4. Real-Time Transcription Flow

1. Frontend opens a WebSocket to `/ws/consultations/{id}/audio` and streams raw PCM/Opus chunks from the mic.
2. Backend forwards chunks to a per-connection Deepgram live-transcription session (server-to-server, so the Deepgram key never reaches the browser).
3. Deepgram returns interim + final transcript events; backend relays them to the frontend over the same WebSocket and persists final segments to `Transcript`.
4. On stream close (doctor stops recording), backend assembles the full transcript and triggers extraction.

## 5. OpenAI Extraction Flow

1. `consultation_service` sends the full transcript to `openai_service.extract_clinical_data()`.
2. OpenAI (Responses API, structured output) is prompted to return **structured JSON** with: `symptoms`, `diagnosis`, `medicines` (name, dosage, frequency, duration), `tests`, `follow_up`.
3. Result is validated against the `ExtractionSchema` (Pydantic) and stored on the `Extraction` row linked to the consultation.
4. Doctor reviews/edits in the UI before finalizing — edits overwrite the stored extraction, not the raw transcript.

## 6. Prescription Generation

- Triggered on finalize. `pdf_service` renders the confirmed extraction + patient/doctor metadata into a PDF (ReportLab/WeasyPrint), stored on disk/object storage and referenced by path on `Prescription`.

## 7. Frontend Structure (`frontend/src/`)

| Path | Responsibility |
|---|---|
| `pages/` | Route-level views (e.g. Consultation, History, PatientList). |
| `components/` | Reusable UI (TranscriptPanel, ExtractionForm, AudioRecorder). |
| `hooks/` | `useAudioStream`, `useConsultationSocket`, `useConsultation`. |
| `services/` | API/WebSocket client wrappers. |
| `store/` | Client-side consultation state (live transcript, extraction draft). |
| `types/` | Shared TypeScript types mirroring backend Pydantic schemas. |

## 8. Why schemas are separate from models

Pydantic `schemas/` define what crosses the wire; SQLAlchemy `models/` define what's stored. Keeping them separate lets the extraction JSON shape evolve (e.g. OpenAI output format changes) without requiring a DB migration, and lets DB columns change (e.g. adding audit fields) without breaking the API contract.
