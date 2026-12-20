import { API_BASE_URL } from '@/lib/config'

export type RecordingStatus =
  | 'UPLOADED'
  | 'CONVERTING'
  | 'TRANSCRIBING'
  | 'TRANSCRIBED'
  | 'CHUNKING'
  | 'SUMMARIZING'
  | 'COMPLETED'
  | 'FAILED'

export interface Recording {
  id: string
  filename: string
  status: RecordingStatus
  error_message: string | null
  language: string | null
  transcript_text: string | null
  summary_text: string | null
  keywords: string[] | null
  title: string | null
  description: string | null
  chapters: Record<string, unknown>[] | null
  created_at: string
  updated_at: string
}

export async function uploadRecording(file: File): Promise<Response> {
  const formData = new FormData()
  formData.append('file', file)

  return fetch(`${API_BASE_URL}/api/v1/recordings`, {
    method: 'POST',
    body: formData,
  })
}
