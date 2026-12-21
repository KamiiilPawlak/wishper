import { render, screen } from '@testing-library/react'
import RecordingsTable from '@/components/RecordingsTable'
import type { Recording } from '@/lib/api'

function buildRecording(overrides: Partial<Recording> = {}): Recording {
  return {
    id: '1',
    filename: 'meeting.mp3',
    status: 'COMPLETED',
    error_message: null,
    language: null,
    duration_seconds: null,
    transcript_text: null,
    summary_text: null,
    keywords: null,
    title: null,
    description: null,
    chapters: null,
    created_at: '2026-12-18T09:15:00Z',
    updated_at: '2026-12-18T09:15:00Z',
    ...overrides,
  }
}

test('renders column headers', () => {
  render(<RecordingsTable tab="all" />)

  expect(screen.getByRole('columnheader', { name: 'Nazwa' })).toBeInTheDocument()
  expect(screen.getByRole('columnheader', { name: 'Czas' })).toBeInTheDocument()
  expect(screen.getByRole('columnheader', { name: 'Data' })).toBeInTheDocument()
  expect(screen.getByRole('columnheader', { name: 'Status' })).toBeInTheDocument()
  expect(screen.getByRole('columnheader', { name: 'Akcje' })).toBeInTheDocument()
})

test('shows an empty state when there are no recordings', () => {
  render(<RecordingsTable tab="all" />)
  expect(screen.getByText('Brak nagrań.')).toBeInTheDocument()
})

test('renders a row per recording with its filename and status', () => {
  const recordings = [
    buildRecording({ id: '1', filename: 'meeting.mp3', status: 'COMPLETED' }),
    buildRecording({ id: '2', filename: 'interview.wav', status: 'FAILED' }),
  ]
  render(<RecordingsTable tab="all" recordings={recordings} />)

  expect(screen.getByText('meeting.mp3')).toBeInTheDocument()
  expect(screen.getByText('Gotowe')).toBeInTheDocument()
  expect(screen.getByText('interview.wav')).toBeInTheDocument()
  expect(screen.getByText('Błąd')).toBeInTheDocument()
  expect(screen.queryByText('Brak nagrań.')).not.toBeInTheDocument()
})

test('renders a formatted duration when available, and a dash otherwise', () => {
  const recordings = [
    buildRecording({ id: '1', filename: 'meeting.mp3', duration_seconds: 125 }),
    buildRecording({ id: '2', filename: 'interview.wav', duration_seconds: null }),
  ]
  render(<RecordingsTable tab="all" recordings={recordings} />)

  expect(screen.getByText('2:05')).toBeInTheDocument()
  expect(screen.getByText('—')).toBeInTheDocument()
})

test('renders open, download and delete actions for each recording', () => {
  render(<RecordingsTable tab="all" recordings={[buildRecording()]} />)

  expect(screen.getByRole('button', { name: 'Otwórz' })).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'Pobierz' })).toBeInTheDocument()
  expect(screen.getByRole('button', { name: 'Usuń' })).toBeInTheDocument()
})
