export type Gender = "male" | "female" | "other";

export interface PatientCreate {
  full_name: string;
  date_of_birth?: string | null;
  gender?: Gender | null;
  phone?: string | null;
  email?: string | null;
}

export interface Patient extends PatientCreate {
  id: string;
  created_at: string;
  updated_at: string;
}
