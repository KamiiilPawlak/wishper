const ACCEPTED_EXTENSIONS = ['mp3', 'wav', 'm4a', 'ogg', 'flac', 'aac', 'webm']

export function isAudioFile(file: File): boolean {
  if (file.type.startsWith('audio/')) return true
  const extension = file.name.split('.').pop()?.toLowerCase()
  return extension !== undefined && ACCEPTED_EXTENSIONS.includes(extension)
}

export function validateAudioFile(file: File, maxSizeMb: number): string | null {
  if (!isAudioFile(file)) {
    return 'Dozwolone są tylko pliki audio (MP3, WAV, M4A, OGG, FLAC, AAC, WEBM).'
  }
  if (file.size > maxSizeMb * 1024 * 1024) {
    return `Plik przekracza maksymalny rozmiar ${maxSizeMb} MB.`
  }
  return null
}
