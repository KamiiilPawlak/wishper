import type { RecordingStatus } from '@/lib/api'

export const STATUS_LABELS: Record<RecordingStatus, string> = {
  UPLOADED: 'Przesłano',
  CONVERTING: 'Konwersja',
  TRANSCRIBING: 'Transkrypcja',
  TRANSCRIBED: 'Transkrypcja gotowa',
  CHUNKING: 'Dzielenie',
  SUMMARIZING: 'Streszczenie',
  COMPLETED: 'Gotowe',
  FAILED: 'Błąd',
}

export const STATUS_BADGE_VARIANT: Record<
  RecordingStatus,
  'secondary' | 'outline' | 'destructive'
> = {
  UPLOADED: 'outline',
  CONVERTING: 'outline',
  TRANSCRIBING: 'outline',
  TRANSCRIBED: 'outline',
  CHUNKING: 'outline',
  SUMMARIZING: 'outline',
  COMPLETED: 'secondary',
  FAILED: 'destructive',
}

export function formatRecordingDate(isoDate: string): string {
  return new Date(isoDate).toLocaleDateString('pl-PL')
}

const TERMINAL_STATUSES: RecordingStatus[] = ['COMPLETED', 'FAILED']

export function isTerminalStatus(status: RecordingStatus): boolean {
  return TERMINAL_STATUSES.includes(status)
}
