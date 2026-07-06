import { useCallback, useEffect, useState } from "react";

import { useConsultationSocket } from "@/hooks/useConsultationSocket";
import { consultationsApi } from "@/services/consultations";
import type { ConsultationDetail, ConsultationStatus } from "@/types/consultation";
import type { Extraction, ExtractionUpdate } from "@/types/extraction";

export function useConsultation(consultationId: string) {
  const [consultation, setConsultation] = useState<ConsultationDetail | null>(null);
  const [extraction, setExtraction] = useState<Extraction | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const socket = useConsultationSocket(consultationId);

  const refresh = useCallback(async () => {
    const detail = await consultationsApi.get(consultationId);
    setConsultation(detail);
    setExtraction(detail.extraction);
    return detail;
  }, [consultationId]);

  useEffect(() => {
    setIsLoading(true);
    refresh()
      .catch((err: unknown) => setError(err instanceof Error ? err.message : "Failed to load consultation"))
      .finally(() => setIsLoading(false));
  }, [refresh]);

  const setStatus = useCallback((status: ConsultationStatus) => {
    setConsultation((prev) => (prev ? { ...prev, status } : prev));
  }, []);

  const startRecording = useCallback(async () => {
    setError(null);
    try {
      await socket.startRecording();
      setStatus("recording");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to start recording");
    }
  }, [socket, setStatus]);

  const stopAndExtract = useCallback(async () => {
    socket.stopRecording();
    setIsProcessing(true);
    setError(null);
    try {
      const result = await consultationsApi.finish(consultationId);
      setExtraction(result);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Extraction failed");
    } finally {
      setIsProcessing(false);
    }
  }, [consultationId, socket, refresh]);

  const saveExtraction = useCallback(
    async (payload: ExtractionUpdate) => {
      setIsProcessing(true);
      setError(null);
      try {
        const result = await consultationsApi.updateExtraction(consultationId, payload);
        setExtraction(result);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to save changes");
      } finally {
        setIsProcessing(false);
      }
    },
    [consultationId],
  );

  const finalize = useCallback(async () => {
    setIsProcessing(true);
    setError(null);
    try {
      await consultationsApi.finalize(consultationId);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to finalize");
    } finally {
      setIsProcessing(false);
    }
  }, [consultationId, refresh]);

  return {
    consultation,
    extraction,
    isLoading,
    isProcessing,
    error: error ?? socket.connectionError,
    transcript: {
      finalSegments: socket.finalSegments,
      interimSegment: socket.interimSegment,
    },
    isRecording: socket.isRecording,
    micError: socket.micError,
    startRecording,
    stopAndExtract,
    saveExtraction,
    finalize,
  };
}
