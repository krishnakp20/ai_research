import type { Medicine, MedicineRead } from "@/types/medicine";

export interface VitalsFields {
  vitals_bp: string | null;
  vitals_pulse: string | null;
  vitals_temperature: string | null;
  vitals_weight: string | null;
}

export interface ExtractionUpdate extends VitalsFields {
  chief_complaints: string[];
  history_of_illness: string | null;
  symptoms: string[];
  diagnosis: string | null;
  tests: string[];
  preventive_aspects: string | null;
  follow_up: string | null;
  medicines: Medicine[];
}

export interface Extraction extends VitalsFields {
  id: string;
  consultation_id: string;
  chief_complaints: string[];
  history_of_illness: string | null;
  symptoms: string[];
  diagnosis: string | null;
  tests: string[];
  preventive_aspects: string | null;
  follow_up: string | null;
  edited_by_doctor: boolean;
  medicines: MedicineRead[];
  created_at: string;
  updated_at: string;
}
