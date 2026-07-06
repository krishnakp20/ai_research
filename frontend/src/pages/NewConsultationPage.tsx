import { useState } from "react";
import type { FormEvent } from "react";
import { useNavigate } from "react-router-dom";

import { consultationsApi } from "@/services/consultations";
import { doctorsApi } from "@/services/doctors";
import { patientsApi } from "@/services/patients";
import type { Gender } from "@/types/patient";

export function NewConsultationPage() {
  const navigate = useNavigate();
  const [doctorName, setDoctorName] = useState("");
  const [doctorEmail, setDoctorEmail] = useState("");
  const [doctorSpecialization, setDoctorSpecialization] = useState("");
  const [doctorRegistrationNumber, setDoctorRegistrationNumber] = useState("");
  const [patientName, setPatientName] = useState("");
  const [patientGender, setPatientGender] = useState<Gender | "">("");
  const [patientDateOfBirth, setPatientDateOfBirth] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    setIsSubmitting(true);
    setError(null);
    try {
      const doctor = await doctorsApi.getOrCreate({
        full_name: doctorName,
        email: doctorEmail,
        specialization: doctorSpecialization || null,
        registration_number: doctorRegistrationNumber || null,
      });
      const patient = await patientsApi.create({
        full_name: patientName,
        gender: patientGender || null,
        date_of_birth: patientDateOfBirth || null,
      });
      const consultation = await consultationsApi.create(patient.id, doctor.id);
      navigate(`/consultations/${consultation.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start consultation");
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="mx-auto max-w-lg p-6">
      <h1 className="mb-6 text-xl font-semibold text-clinical-700">New Consultation</h1>
      <form onSubmit={handleSubmit} className="flex flex-col gap-4">
        <fieldset className="flex flex-col gap-2 rounded-lg border border-slate-200 p-4">
          <legend className="px-1 text-sm font-medium text-slate-600">Doctor</legend>
          <input
            required
            placeholder="Full name"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={doctorName}
            onChange={(e) => setDoctorName(e.target.value)}
          />
          <input
            required
            type="email"
            placeholder="Email"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={doctorEmail}
            onChange={(e) => setDoctorEmail(e.target.value)}
          />
          <input
            placeholder="Specialization (optional, e.g. Consultant Gastroenterology)"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={doctorSpecialization}
            onChange={(e) => setDoctorSpecialization(e.target.value)}
          />
          <input
            placeholder="Registration No. (optional, e.g. RMC-26586)"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={doctorRegistrationNumber}
            onChange={(e) => setDoctorRegistrationNumber(e.target.value)}
          />
          <p className="text-xs text-slate-400">
            Only used when this email is first registered — later consultations reuse the existing doctor record.
          </p>
        </fieldset>

        <fieldset className="flex flex-col gap-2 rounded-lg border border-slate-200 p-4">
          <legend className="px-1 text-sm font-medium text-slate-600">Patient</legend>
          <input
            required
            placeholder="Full name"
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={patientName}
            onChange={(e) => setPatientName(e.target.value)}
          />
          <select
            className="rounded-md border border-slate-300 px-3 py-2 text-sm"
            value={patientGender}
            onChange={(e) => setPatientGender(e.target.value as Gender | "")}
          >
            <option value="">Gender (optional)</option>
            <option value="male">Male</option>
            <option value="female">Female</option>
            <option value="other">Other</option>
          </select>
          <label className="text-xs text-slate-500">
            Date of birth (optional, shown as age on the prescription)
            <input
              type="date"
              className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
              value={patientDateOfBirth}
              onChange={(e) => setPatientDateOfBirth(e.target.value)}
            />
          </label>
        </fieldset>

        {error && <p className="text-sm text-red-600">{error}</p>}

        <button
          type="submit"
          disabled={isSubmitting}
          className="rounded-md bg-clinical-600 px-4 py-2 text-sm font-medium text-white hover:bg-clinical-700 disabled:opacity-50"
        >
          {isSubmitting ? "Starting..." : "Start Consultation"}
        </button>
      </form>
    </div>
  );
}
