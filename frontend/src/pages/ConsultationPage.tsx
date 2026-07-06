import { useParams } from "react-router-dom";

import { ExtractionReviewForm } from "@/components/ExtractionReviewForm";
import { RecordingControls } from "@/components/RecordingControls";
import { TranscriptPanel } from "@/components/TranscriptPanel";
import { useConsultation } from "@/hooks/useConsultation";
import { prescriptionDownloadUrl } from "@/services/apiClient";

export function ConsultationPage() {
  const { consultationId } = useParams<{ consultationId: string }>();

  if (!consultationId) {
    return <p className="p-6 text-red-600">Missing consultation id.</p>;
  }

  return <ConsultationView consultationId={consultationId} />;
}

function ConsultationView({ consultationId }: { consultationId: string }) {
  const {
    consultation,
    extraction,
    isLoading,
    isProcessing,
    error,
    transcript,
    isRecording,
    micError,
    startRecording,
    stopAndExtract,
    saveExtraction,
    finalize,
  } = useConsultation(consultationId);

  if (isLoading) {
    return <p className="p-6 text-slate-500">Loading consultation...</p>;
  }

  if (!consultation) {
    return <p className="p-6 text-red-600">Consultation not found.</p>;
  }

  return (
    <div className="mx-auto flex max-w-4xl flex-col gap-4 p-6">
      <h1 className="text-xl font-semibold text-clinical-700">Consultation</h1>

      <RecordingControls
        status={consultation.status}
        isRecording={isRecording}
        isProcessing={isProcessing}
        micError={micError}
        onStart={() => void startRecording()}
        onStop={() => void stopAndExtract()}
      />

      {error && <p className="text-sm text-red-600">{error}</p>}

      {(consultation.status === "created" || consultation.status === "recording") && (
        <div className="h-72">
          <TranscriptPanel segments={transcript.finalSegments} interimSegment={transcript.interimSegment} />
        </div>
      )}

      {(consultation.status === "transcribing" || consultation.status === "extracting") && (
        <p className="text-sm text-slate-500">Extracting clinical data from the transcript...</p>
      )}

      {consultation.status === "review" && extraction && (
        <ExtractionReviewForm
          extraction={extraction}
          isProcessing={isProcessing}
          onSave={(payload) => void saveExtraction(payload)}
          onFinalize={() => void finalize()}
        />
      )}

      {consultation.status === "finalized" && consultation.prescription && (
        <div className="rounded-lg border border-green-200 bg-green-50 p-4">
          <p className="mb-2 text-sm text-green-800">Consultation finalized.</p>
          <a
            href={prescriptionDownloadUrl(consultation.prescription.id)}
            className="text-sm font-medium text-clinical-600 hover:underline"
          >
            Download prescription PDF
          </a>
        </div>
      )}
    </div>
  );
}
