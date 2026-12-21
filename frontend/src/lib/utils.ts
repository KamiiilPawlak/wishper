export { cn } from 'cn'

export function createUploadId(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`
}

export function triggerBlobDownload(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}
