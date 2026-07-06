import type { Extraction } from "@/types/extraction";
import type { Prescription } from "@/types/prescription";
import type { TranscriptSegment } from "@/types/transcript";

export type ConsultationStatus =
  | "created"
  | "recording"
  | "transcribing"
  | "extracting"
  | "review"
  | "finalized";

export interface Consultation {
  id: string;
  patient_id: string;
  doctor_id: string;
  status: ConsultationStatus;
  started_at: string | null;
  ended_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConsultationDetail extends Consultation {
  transcript_segments: TranscriptSegment[];
  extraction: Extraction | null;
  prescription: Prescription | null;
}
