/**
 * TypeScript types for Call logs
 */

export interface TranscriptEntry {
  speaker: 'user' | 'system';
  text: string;
  timestamp: string;
}

export interface NLUResult {
  intent: string;
  confidence: number;
  entities: Record<string, any>;
  timestamp: string;
}

export interface Call {
  id: string;
  call_sid: string;
  session_id: string;
  caller_number: string;
  called_number: string;
  flow_id?: string;
  start_time: string;
  end_time?: string;
  duration_seconds?: number;
  status: 'in_progress' | 'completed' | 'transferred' | 'failed';
  end_reason?: string;
  transcript: TranscriptEntry[];
  nlu_results: NLUResult[];
  context: Record<string, any>;
  recording_url?: string;
  recording_duration?: number;
  created_at: string;
  updated_at: string;
}

export interface CallListResponse {
  calls: Call[];
  total: number;
  page: number;
  limit: number;
}

export interface CallDetailResponse {
  call: Call;
  flow_name?: string;
  transcript: TranscriptEntry[];
  nlu_results: NLUResult[];
}

export interface CallStats {
  total_calls: number;
  calls_by_status: Record<string, number>;
  average_duration_seconds: number;
  period: {
    start?: string;
    end?: string;
  };
}
