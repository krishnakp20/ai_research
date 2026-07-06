import { apiClient } from "@/services/apiClient";
import type { Consultation, ConsultationDetail } from "@/types/consultation";
import type { Extraction, ExtractionUpdate } from "@/types/extraction";
import type { Prescription } from "@/types/prescription";

export const consultationsApi = {
  create: (patientId: string, doctorId: string) =>
    apiClient.post<Consultation>("/consultations", { patient_id: patientId, doctor_id: doctorId }),
  list: () => apiClient.get<Consultation[]>("/consultations"),
  get: (id: string) => apiClient.get<ConsultationDetail>(`/consultations/${id}`),
  finish: (id: string) => apiClient.post<Extraction>(`/consultations/${id}/finish`),
  updateExtraction: (id: string, payload: ExtractionUpdate) =>
    apiClient.put<Extraction>(`/consultations/${id}/extraction`, payload),
  finalize: (id: string) => apiClient.post<Prescription>(`/consultations/${id}/finalize`),
};
