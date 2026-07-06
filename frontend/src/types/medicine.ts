export interface Medicine {
  name: string;
  dosage?: string | null;
  frequency?: string | null;
  duration?: string | null;
  instructions?: string | null;
}

export interface MedicineRead extends Medicine {
  id: number;
}
