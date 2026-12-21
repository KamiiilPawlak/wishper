import { useEffect, useState } from 'react'
import { ArrowLeft, Download } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { downloadRecordingSrt, getRecording, type Recording } from '@/lib/api'
import { STATUS_BADGE_VARIANT, STATUS_LABELS, formatRecordingDate } from '@/lib/recordings'
import { triggerBlobDownload } from '@/lib/utils'

interface RecordingDetailProps {
  recordingId: string
  onBack: () => void
}

function RecordingDetail({ recordingId, onBack }: RecordingDetailProps) {
  const [recording, setRecording] = useState<Recording | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    getRecording(recordingId)
      .then((data) => {
        if (!cancelled) setRecording(data)
      })
      .catch(() => {
        if (!cancelled) setError('Nie udało się wczytać nagrania.')
      })

    return () => {
      cancelled = true
    }
  }, [recordingId])

  async function handleDownload() {
    if (!recording) return

    try {
      const blob = await downloadRecordingSrt(recording.id)
      const srtFilename = `${recording.filename.replace(/\.[^./]+$/, '')}.srt`
      triggerBlobDownload(blob, srtFilename)
    } catch {
      window.alert('Napisy nie są jeszcze dostępne lub nie udało się ich pobrać.')
    }
  }

  return (
    <section className="flex min-h-0 flex-1 flex-col gap-6 pt-4 pb-10 sm:pb-16">
      <Button
        type="button"
        variant="ghost"
        className="w-fit px-2"
        aria-label="Wróć do listy nagrań"
        onClick={onBack}
      >
        <ArrowLeft />
        Wróć
      </Button>

      {error && <p className="text-destructive text-sm">{error}</p>}

      {recording && (
        <div className="border-border bg-card flex flex-col gap-4 rounded-xl border p-6">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="text-xl font-semibold tracking-tight">
                {recording.title ?? recording.filename}
              </h1>
              <p className="text-muted-foreground text-sm">
                {formatRecordingDate(recording.created_at)}
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant={STATUS_BADGE_VARIANT[recording.status]} className="border-current/30">
                {STATUS_LABELS[recording.status]}
              </Badge>
              <Button type="button" variant="outline" size="sm" onClick={handleDownload}>
                <Download />
                Pobierz SRT
              </Button>
            </div>
          </div>

          {recording.description && <p className="text-sm">{recording.description}</p>}

          {recording.keywords && recording.keywords.length > 0 && (
            <div className="flex flex-wrap gap-1">
              {recording.keywords.map((keyword) => (
                <Badge key={keyword} variant="outline">
                  {keyword}
                </Badge>
              ))}
            </div>
          )}

          {recording.summary_text && (
            <div className="flex flex-col gap-1">
              <h2 className="text-sm font-medium">Streszczenie</h2>
              <p className="text-muted-foreground text-sm whitespace-pre-line">
                {recording.summary_text}
              </p>
            </div>
          )}

          {recording.transcript_text && (
            <div className="flex flex-col gap-1">
              <h2 className="text-sm font-medium">Transkrypcja</h2>
              <p className="text-muted-foreground max-h-80 overflow-y-auto text-sm whitespace-pre-line">
                {recording.transcript_text}
              </p>
            </div>
          )}

          {recording.error_message && (
            <p className="text-destructive text-sm">{recording.error_message}</p>
          )}
        </div>
      )}
    </section>
  )
}

export default RecordingDetail
