import type { TranscriptEvent } from "@/types/transcript";

interface TranscriptPanelProps {
  segments: TranscriptEvent[];
  interimSegment: TranscriptEvent | null;
}

const speakerLabel: Record<TranscriptEvent["speaker"], string> = {
  doctor: "Doctor",
  patient: "Patient",
  unknown: "Speaker",
};

const speakerStyle: Record<TranscriptEvent["speaker"], string> = {
  doctor: "bg-clinical-50 border-clinical-200 text-clinical-700",
  patient: "bg-slate-100 border-slate-200 text-slate-700",
  unknown: "bg-slate-100 border-slate-200 text-slate-500",
};

export function TranscriptPanel({ segments, interimSegment }: TranscriptPanelProps) {
  return (
    <div className="flex h-full flex-col gap-2 overflow-y-auto rounded-lg border border-slate-200 bg-white p-4">
      {segments.length === 0 && !interimSegment && (
        <p className="text-sm text-slate-400">Transcript will appear here once recording starts.</p>
      )}
      {segments.map((segment, index) => (
        <div key={index} className={`rounded-md border px-3 py-2 text-sm ${speakerStyle[segment.speaker]}`}>
          <span className="mr-2 font-semibold">{speakerLabel[segment.speaker]}:</span>
          {segment.text}
        </div>
      ))}
      {interimSegment && (
        <div className="rounded-md border border-dashed border-slate-300 px-3 py-2 text-sm italic text-slate-400">
          <span className="mr-2 font-semibold">{speakerLabel[interimSegment.speaker]}:</span>
          {interimSegment.text}
        </div>
      )}
    </div>
  );
}
