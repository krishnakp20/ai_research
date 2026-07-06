import { ApiError, apiClient } from "@/services/apiClient";
import type { Doctor, DoctorCreate } from "@/types/doctor";

export const doctorsApi = {
  create: (payload: DoctorCreate) => apiClient.post<Doctor>("/doctors", payload),
  list: () => apiClient.get<Doctor[]>("/doctors"),
  get: (id: string) => apiClient.get<Doctor>(`/doctors/${id}`),

  /** Creates the doctor, or reuses the existing one if that email is already
   * registered (email is unique — a fresh "New Consultation" submit for a
   * doctor who's already in the system would otherwise 409). */
  async getOrCreate(payload: DoctorCreate): Promise<Doctor> {
    try {
      return await doctorsApi.create(payload);
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        const doctors = await doctorsApi.list();
        const existing = doctors.find((d) => d.email.toLowerCase() === payload.email.toLowerCase());
        if (existing) return existing;
      }
      throw err;
    }
  },
};
