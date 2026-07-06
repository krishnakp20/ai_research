export type Speaker = "doctor" | "patient" | "unknown";

export interface TranscriptSegment {
  id: number;
  speaker: Speaker;
  speaker_channel: number | null;
  text: string;
  is_final: boolean;
  start_time: number;
  end_time: number;
}

export interface TranscriptEvent {
  type: "interim" | "final";
  speaker: Speaker;
  speaker_channel: number | null;
  text: string;
  start_time: number;
  end_time: number;
}
