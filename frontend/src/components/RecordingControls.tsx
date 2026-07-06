interface RecordingControlsProps {
  status: string;
  isRecording: boolean;
  isProcessing: boolean;
  micError: string | null;
  onStart: () => void;
  onStop: () => void;
}

export function RecordingControls({
  status,
  isRecording,
  isProcessing,
  micError,
  onStart,
  onStop,
}: RecordingControlsProps) {
  return (
    <div className="flex items-center gap-4 rounded-lg border border-slate-200 bg-white p-4">
      <span className="text-sm font-medium uppercase tracking-wide text-slate-500">{status}</span>

      {status === "created" && (
        <button
          type="button"
          onClick={onStart}
          className="rounded-md bg-clinical-600 px-4 py-2 text-sm font-medium text-white hover:bg-clinical-700"
        >
          Start Recording
        </button>
      )}

      {status === "recording" && (
        <button
          type="button"
          onClick={onStop}
          disabled={isProcessing}
          className="rounded-md bg-red-600 px-4 py-2 text-sm font-medium text-white hover:bg-red-700 disabled:opacity-50"
        >
          {isProcessing ? "Processing..." : "Stop & Extract"}
        </button>
      )}

      {isRecording && <span className="h-2 w-2 animate-pulse rounded-full bg-red-500" />}
      {micError && <span className="text-sm text-red-600">{micError}</span>}
    </div>
  );
}
