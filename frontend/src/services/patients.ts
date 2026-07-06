import { apiClient } from "@/services/apiClient";
import type { Patient, PatientCreate } from "@/types/patient";

export const patientsApi = {
  create: (payload: PatientCreate) => apiClient.post<Patient>("/patients", payload),
  list: () => apiClient.get<Patient[]>("/patients"),
  get: (id: string) => apiClient.get<Patient>(`/patients/${id}`),
};
