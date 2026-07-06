export interface DoctorCreate {
  full_name: string;
  email: string;
  specialization?: string | null;
  registration_number?: string | null;
  phone?: string | null;
}

export interface Doctor extends DoctorCreate {
  id: string;
  created_at: string;
  updated_at: string;
}
