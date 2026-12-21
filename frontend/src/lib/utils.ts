export { cn } from 'cn'

export function createUploadId(): string {
  return `${Date.now()}-${Math.random().toString(36).slice(2)}`
}
