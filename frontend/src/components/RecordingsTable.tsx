import { Download, FileAudio, FolderOpen, Trash2 } from 'lucide-react'

import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { deleteRecording, downloadRecordingSrt, type Recording } from '@/lib/api'
import {
  formatDuration,
  formatRecordingDate,
  STATUS_BADGE_VARIANT,
  STATUS_LABELS,
} from '@/lib/recordings'
import { triggerBlobDownload } from '@/lib/utils'

type TabFilter = 'all' | 'in_progress' | 'done'

interface RecordingsTableProps {
  tab: TabFilter
  recordings?: Recording[]
  onOpen?: (recording: Recording) => void
  onDeleted?: (id: string) => void
}

function RecordingsTable({ recordings = [], onOpen, onDeleted }: RecordingsTableProps) {
  async function handleDownload(recording: Recording) {
    try {
      const blob = await downloadRecordingSrt(recording.id)
      const srtFilename = `${recording.filename.replace(/\.[^./]+$/, '')}.srt`
      triggerBlobDownload(blob, srtFilename)
    } catch {
      window.alert('Napisy nie są jeszcze dostępne lub nie udało się ich pobrać.')
    }
  }

  async function handleDelete(recording: Recording) {
    if (!window.confirm(`Usunąć nagranie „${recording.filename}”?`)) return

    try {
      await deleteRecording(recording.id)
      onDeleted?.(recording.id)
    } catch {
      window.alert('Nie udało się usunąć nagrania. Spróbuj ponownie.')
    }
  }

  return (
    <Table>
      <TableHeader>
        <TableRow>
          <TableHead className="w-2/5">Nazwa</TableHead>
          <TableHead className="text-center">Czas</TableHead>
          <TableHead className="text-center">Data</TableHead>
          <TableHead className="text-center">Status</TableHead>
          <TableHead className="text-right">Akcje</TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {recordings.length === 0 ? (
          <TableRow className="hover:bg-transparent">
            <TableCell colSpan={5} className="h-32 text-center">
              <div className="text-muted-foreground flex flex-col items-center justify-center gap-2">
                <FileAudio className="size-6" aria-hidden="true" />
                <span className="text-sm">Brak nagrań.</span>
              </div>
            </TableCell>
          </TableRow>
        ) : (
          recordings.map((recording) => (
            <TableRow key={recording.id}>
              <TableCell className="font-medium">{recording.filename}</TableCell>
              <TableCell className="text-muted-foreground text-center">
                {formatDuration(recording.duration_seconds)}
              </TableCell>
              <TableCell className="text-muted-foreground text-center">
                {formatRecordingDate(recording.created_at)}
              </TableCell>
              <TableCell className="text-center">
                <Badge
                  variant={STATUS_BADGE_VARIANT[recording.status]}
                  className="border-current/30"
                >
                  {STATUS_LABELS[recording.status]}
                </Badge>
              </TableCell>
              <TableCell>
                <div className="flex justify-end gap-1">
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon-sm"
                    aria-label="Otwórz"
                    onClick={() => onOpen?.(recording)}
                  >
                    <FolderOpen />
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon-sm"
                    aria-label="Pobierz"
                    onClick={() => handleDownload(recording)}
                  >
                    <Download />
                  </Button>
                  <Button
                    type="button"
                    variant="ghost"
                    size="icon-sm"
                    aria-label="Usuń"
                    onClick={() => handleDelete(recording)}
                  >
                    <Trash2 />
                  </Button>
                </div>
              </TableCell>
            </TableRow>
          ))
        )}
      </TableBody>
    </Table>
  )
}

export default RecordingsTable
