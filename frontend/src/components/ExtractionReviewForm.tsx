import { useEffect, useState } from "react";

import type { Extraction, ExtractionUpdate } from "@/types/extraction";
import type { Medicine } from "@/types/medicine";

interface ExtractionReviewFormProps {
  extraction: Extraction;
  isProcessing: boolean;
  onSave: (payload: ExtractionUpdate) => void;
  onFinalize: () => void;
}

function listToText(items: string[]): string {
  return items.join(", ");
}

function textToList(value: string): string[] {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}

export function ExtractionReviewForm({ extraction, isProcessing, onSave, onFinalize }: ExtractionReviewFormProps) {
  const [chiefComplaints, setChiefComplaints] = useState(listToText(extraction.chief_complaints));
  const [historyOfIllness, setHistoryOfIllness] = useState(extraction.history_of_illness ?? "");
  const [symptoms, setSymptoms] = useState(listToText(extraction.symptoms));
  const [diagnosis, setDiagnosis] = useState(extraction.diagnosis ?? "");
  const [tests, setTests] = useState(listToText(extraction.tests));
  const [preventiveAspects, setPreventiveAspects] = useState(extraction.preventive_aspects ?? "");
  const [followUp, setFollowUp] = useState(extraction.follow_up ?? "");
  const [vitalsBp, setVitalsBp] = useState(extraction.vitals_bp ?? "");
  const [vitalsPulse, setVitalsPulse] = useState(extraction.vitals_pulse ?? "");
  const [vitalsTemperature, setVitalsTemperature] = useState(extraction.vitals_temperature ?? "");
  const [vitalsWeight, setVitalsWeight] = useState(extraction.vitals_weight ?? "");
  const [medicines, setMedicines] = useState<Medicine[]>(extraction.medicines);

  useEffect(() => {
    setChiefComplaints(listToText(extraction.chief_complaints));
    setHistoryOfIllness(extraction.history_of_illness ?? "");
    setSymptoms(listToText(extraction.symptoms));
    setDiagnosis(extraction.diagnosis ?? "");
    setTests(listToText(extraction.tests));
    setPreventiveAspects(extraction.preventive_aspects ?? "");
    setFollowUp(extraction.follow_up ?? "");
    setVitalsBp(extraction.vitals_bp ?? "");
    setVitalsPulse(extraction.vitals_pulse ?? "");
    setVitalsTemperature(extraction.vitals_temperature ?? "");
    setVitalsWeight(extraction.vitals_weight ?? "");
    setMedicines(extraction.medicines);
  }, [extraction]);

  const updateMedicine = (index: number, field: keyof Medicine, value: string) => {
    setMedicines((prev) => prev.map((med, i) => (i === index ? { ...med, [field]: value } : med)));
  };

  const addMedicine = () => {
    setMedicines((prev) => [...prev, { name: "", dosage: "", frequency: "", duration: "", instructions: "" }]);
  };

  const removeMedicine = (index: number) => {
    setMedicines((prev) => prev.filter((_, i) => i !== index));
  };

  const buildPayload = (): ExtractionUpdate => ({
    chief_complaints: textToList(chiefComplaints),
    history_of_illness: historyOfIllness.trim() || null,
    symptoms: textToList(symptoms),
    diagnosis: diagnosis.trim() || null,
    tests: textToList(tests),
    preventive_aspects: preventiveAspects.trim() || null,
    follow_up: followUp.trim() || null,
    vitals_bp: vitalsBp.trim() || null,
    vitals_pulse: vitalsPulse.trim() || null,
    vitals_temperature: vitalsTemperature.trim() || null,
    vitals_weight: vitalsWeight.trim() || null,
    medicines: medicines.filter((med) => med.name.trim().length > 0),
  });

  return (
    <div className="flex flex-col gap-4 rounded-lg border border-slate-200 bg-white p-4">
      <div>
        <label className="text-sm font-medium text-slate-600">Chief Complaints (comma-separated)</label>
        <input
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={chiefComplaints}
          onChange={(e) => setChiefComplaints(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">History of Past Illness / Drug / Allergy</label>
        <textarea
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          rows={2}
          value={historyOfIllness}
          onChange={(e) => setHistoryOfIllness(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">Symptoms (comma-separated)</label>
        <input
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={symptoms}
          onChange={(e) => setSymptoms(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">Diagnosis</label>
        <textarea
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          rows={2}
          value={diagnosis}
          onChange={(e) => setDiagnosis(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">Investigation Plan / Tests (comma-separated)</label>
        <input
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={tests}
          onChange={(e) => setTests(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">Preventive Aspects</label>
        <input
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={preventiveAspects}
          onChange={(e) => setPreventiveAspects(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">Review / Follow-up</label>
        <input
          className="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
          value={followUp}
          onChange={(e) => setFollowUp(e.target.value)}
        />
      </div>

      <div>
        <label className="text-sm font-medium text-slate-600">
          Vitals — rarely captured in speech, fill in manually if known
        </label>
        <div className="mt-1 grid grid-cols-4 gap-2">
          <input
            className="rounded-md border border-slate-300 px-2 py-1 text-sm"
            placeholder="BP"
            value={vitalsBp}
            onChange={(e) => setVitalsBp(e.target.value)}
          />
          <input
            className="rounded-md border border-slate-300 px-2 py-1 text-sm"
            placeholder="Pulse"
            value={vitalsPulse}
            onChange={(e) => setVitalsPulse(e.target.value)}
          />
          <input
            className="rounded-md border border-slate-300 px-2 py-1 text-sm"
            placeholder="Temp"
            value={vitalsTemperature}
            onChange={(e) => setVitalsTemperature(e.target.value)}
          />
          <input
            className="rounded-md border border-slate-300 px-2 py-1 text-sm"
            placeholder="Weight"
            value={vitalsWeight}
            onChange={(e) => setVitalsWeight(e.target.value)}
          />
        </div>
      </div>

      <div>
        <div className="flex items-center justify-between">
          <label className="text-sm font-medium text-slate-600">Medicines</label>
          <button type="button" onClick={addMedicine} className="text-sm text-clinical-600 hover:underline">
            + Add medicine
          </button>
        </div>
        <div className="mt-2 flex flex-col gap-2">
          {medicines.map((med, index) => (
            <div key={index} className="grid grid-cols-5 gap-2">
              <input
                className="rounded-md border border-slate-300 px-2 py-1 text-sm"
                placeholder="Name"
                value={med.name}
                onChange={(e) => updateMedicine(index, "name", e.target.value)}
              />
              <input
                className="rounded-md border border-slate-300 px-2 py-1 text-sm"
                placeholder="Dosage"
                value={med.dosage ?? ""}
                onChange={(e) => updateMedicine(index, "dosage", e.target.value)}
              />
              <input
                className="rounded-md border border-slate-300 px-2 py-1 text-sm"
                placeholder="Frequency"
                value={med.frequency ?? ""}
                onChange={(e) => updateMedicine(index, "frequency", e.target.value)}
              />
              <input
                className="rounded-md border border-slate-300 px-2 py-1 text-sm"
                placeholder="Duration"
                value={med.duration ?? ""}
                onChange={(e) => updateMedicine(index, "duration", e.target.value)}
              />
              <button type="button" onClick={() => removeMedicine(index)} className="text-sm text-red-600">
                Remove
              </button>
            </div>
          ))}
        </div>
      </div>

      <div className="flex justify-end gap-2 pt-2">
        <button
          type="button"
          disabled={isProcessing}
          onClick={() => onSave(buildPayload())}
          className="rounded-md border border-clinical-600 px-4 py-2 text-sm font-medium text-clinical-600 hover:bg-clinical-50 disabled:opacity-50"
        >
          Save changes
        </button>
        <button
          type="button"
          disabled={isProcessing}
          onClick={onFinalize}
          className="rounded-md bg-clinical-600 px-4 py-2 text-sm font-medium text-white hover:bg-clinical-700 disabled:opacity-50"
        >
          Finalize & Generate Prescription
        </button>
      </div>
    </div>
  );
}
