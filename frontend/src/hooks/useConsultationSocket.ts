import { useCallback, useEffect, useRef, useState } from "react";

import { useAudioRecorder } from "@/hooks/useAudioRecorder";
import type { TranscriptEvent } from "@/types/transcript";

const WS_BASE_URL = import.meta.env.VITE_WS_BASE_URL;

export function useConsultationSocket(consultationId: string | null) {
  const [finalSegments, setFinalSegments] = useState<TranscriptEvent[]>([]);
  const [interimSegment, setInterimSegment] = useState<TranscriptEvent | null>(null);
  const [connectionError, setConnectionError] = useState<string | null>(null);
  const socketRef = useRef<WebSocket | null>(null);

  const handleAudioChunk = useCallback((chunk: ArrayBuffer) => {
    if (socketRef.current?.readyState === WebSocket.OPEN) {
      socketRef.current.send(chunk);
    }
  }, []);

  const recorder = useAudioRecorder({ onAudioChunk: handleAudioChunk });

  const connect = useCallback((): Promise<void> => {
    return new Promise((resolve, reject) => {
      if (!consultationId) {
        reject(new Error("No consultation selected"));
        return;
      }

      const socket = new WebSocket(`${WS_BASE_URL}/ws/consultations/${consultationId}/audio`);
      socket.binaryType = "arraybuffer";
      socketRef.current = socket;

      socket.onopen = () => resolve();

      socket.onerror = () => {
        setConnectionError("Connection to the transcription service failed");
        reject(new Error("WebSocket connection failed"));
      };

      socket.onmessage = (event) => {
        const data = JSON.parse(event.data as string) as TranscriptEvent;
        if (data.type === "final") {
          setFinalSegments((prev) => [...prev, data]);
          setInterimSegment(null);
        } else {
          setInterimSegment(data);
        }
      };

      socket.onclose = () => {
        socketRef.current = null;
      };
    });
  }, [consultationId]);

  const startRecording = useCallback(async () => {
    setConnectionError(null);
    await connect();
    await recorder.start();
  }, [connect, recorder]);

  const stopRecording = useCallback(() => {
    recorder.stop();
    socketRef.current?.close();
    socketRef.current = null;
  }, [recorder]);

  useEffect(() => {
    return () => {
      recorder.stop();
      socketRef.current?.close();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return {
    startRecording,
    stopRecording,
    isRecording: recorder.isRecording,
    finalSegments,
    interimSegment,
    micError: recorder.error,
    connectionError,
  };
}
