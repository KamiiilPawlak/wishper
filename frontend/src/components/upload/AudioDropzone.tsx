import { useRef, useState } from 'react'
import { UploadCloud } from 'lucide-react'
import { uploadRecording } from '@/lib/api'
import { cn } from '@/lib/utils'
import { useUploadStore } from '@/stores/uploadStore'

function createUploadId() {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`
}

const ACCEPTED_EXTENSIONS = ['mp3', 'wav', 'm4a', 'ogg', 'flac', 'aac', 'webm']
const DEFAULT_MAX_SIZE_MB = 150

interface AudioDropzoneProps {
  onFileSelected?: (file: File) => void
  maxSizeMb?: number
  className?: string
}

function isAudioFile(file: File) {
  if (file.type.startsWith('audio/')) return true
  const extension = file.name.split('.').pop()?.toLowerCase()
  return extension !== undefined && ACCEPTED_EXTENSIONS.includes(extension)
}

function AudioDropzone({
  onFileSelected,
  maxSizeMb = DEFAULT_MAX_SIZE_MB,
  className,
}: AudioDropzoneProps) {
  const inputRef = useRef<HTMLInputElement>(null)
  const [isDragging, setIsDragging] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const addUpload = useUploadStore((state) => state.addUpload)
  const updateUpload = useUploadStore((state) => state.updateUpload)

  function validate(file: File): string | null {
    if (!isAudioFile(file)) {
      return 'Dozwolone są tylko pliki audio (MP3, WAV, M4A, OGG, FLAC, AAC, WEBM).'
    }
    if (file.size > maxSizeMb * 1024 * 1024) {
      return `Plik przekracza maksymalny rozmiar ${maxSizeMb} MB.`
    }
    return null
  }

  async function handleFile(file: File) {
    const validationError = validate(file)
    if (validationError) {
      setError(validationError)
      return
    }

    const uploadId = createUploadId()
    addUpload({ id: uploadId, filename: file.name, status: 'uploading' })

    try {
      const response = await uploadRecording(file)

      if (response.status === 413) {
        const message = 'Plik przekracza maksymalny rozmiar dozwolony przez serwer.'
        setError(message)
        updateUpload(uploadId, { status: 'error', errorMessage: message })
        return
      }
      if (!response.ok) {
        const message = 'Nie udało się przesłać pliku. Spróbuj ponownie.'
        setError(message)
        updateUpload(uploadId, { status: 'error', errorMessage: message })
        return
      }

      setError(null)
      updateUpload(uploadId, { status: 'success' })
      onFileSelected?.(file)
    } catch {
      const message = 'Nie udało się połączyć z serwerem. Spróbuj ponownie.'
      setError(message)
      updateUpload(uploadId, { status: 'error', errorMessage: message })
    }
  }

  function handleDrop(event: React.DragEvent<HTMLDivElement>) {
    event.preventDefault()
    setIsDragging(false)
    const file = event.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  function handleInputChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0]
    if (file) handleFile(file)
    event.target.value = ''
  }

  function openFileDialog() {
    inputRef.current?.click()
  }

  return (
    <div className={className}>
      <div
        role="button"
        tabIndex={0}
        aria-label="Dodaj plik audio"
        onClick={openFileDialog}
        onKeyDown={(event) => {
          if (event.key === 'Enter' || event.key === ' ') {
            event.preventDefault()
            openFileDialog()
          }
        }}
        onDragOver={(event) => {
          event.preventDefault()
          setIsDragging(true)
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        className={cn(
          'bg-muted flex min-h-20 w-full cursor-pointer items-center justify-center gap-3 rounded-lg border-2 border-dashed px-4 py-3 font-roboto text-sm transition-colors sm:justify-start',
          isDragging ? 'border-primary bg-muted/70' : 'border-border hover:bg-muted/70',
          error && 'border-destructive',
        )}
      >
        <input
          ref={inputRef}
          type="file"
          accept="audio/*"
          className="hidden"
          onChange={handleInputChange}
        />
        <UploadCloud className="text-muted-foreground size-9 shrink-0" aria-hidden="true" />
        <div className="flex flex-col">
          <span className="font-medium">Przeciągnij plik audio lub kliknij, aby wybrać</span>
          <span className="text-muted-foreground hidden text-xs sm:block">
            MP3, WAV, M4A i inne — maks. {maxSizeMb} MB
          </span>
        </div>
      </div>
      {error && (
        <p role="alert" className="text-destructive mt-1 text-xs">
          {error}
        </p>
      )}
    </div>
  )
}

export default AudioDropzone
