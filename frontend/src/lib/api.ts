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
  duration_seconds: number | null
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

export type RecordingsTab = 'all' | 'in_progress' | 'done'

export interface ListRecordingsParams {
  tab?: RecordingsTab
  q?: string
}

export async function listRecordings(params: ListRecordingsParams = {}): Promise<Recording[]> {
  const searchParams = new URLSearchParams()
  if (params.tab) searchParams.set('tab', params.tab)
  if (params.q) searchParams.set('q', params.q)

  const queryString = searchParams.toString()
  const response = await fetch(
    `${API_BASE_URL}/api/v1/recordings${queryString ? `?${queryString}` : ''}`,
  )

  if (!response.ok) {
    throw new Error(`Failed to list recordings: ${response.status}`)
  }

  return response.json() as Promise<Recording[]>
}

export async function getRecording(id: string): Promise<Recording> {
  const response = await fetch(`${API_BASE_URL}/api/v1/recordings/${id}`)

  if (!response.ok) {
    throw new Error(`Failed to get recording: ${response.status}`)
  }

  return response.json() as Promise<Recording>
}

export async function deleteRecording(id: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/recordings/${id}`, {
    method: 'DELETE',
  })

  if (!response.ok) {
    throw new Error(`Failed to delete recording: ${response.status}`)
  }
}

export async function downloadRecordingSrt(id: string): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}/api/v1/recordings/${id}/srt`)

  if (!response.ok) {
    throw new Error(`Failed to download subtitles: ${response.status}`)
  }

  return response.blob()
}
