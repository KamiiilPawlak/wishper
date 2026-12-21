import { create } from 'zustand'

export type UploadStatus = 'uploading' | 'success' | 'error'

export interface UploadItem {
  id: string
  filename: string
  status: UploadStatus
  errorMessage?: string
}

interface UploadState {
  uploads: UploadItem[]
  addUpload: (item: UploadItem) => void
  updateUpload: (id: string, changes: Partial<Omit<UploadItem, 'id'>>) => void
  removeUpload: (id: string) => void
  clearUploads: () => void
}

export const useUploadStore = create<UploadState>((set) => ({
  uploads: [],
  addUpload: (item) => set((state) => ({ uploads: [...state.uploads, item] })),
  updateUpload: (id, changes) =>
    set((state) => ({
      uploads: state.uploads.map((upload) =>
        upload.id === id ? { ...upload, ...changes } : upload,
      ),
    })),
  removeUpload: (id) =>
    set((state) => ({ uploads: state.uploads.filter((upload) => upload.id !== id) })),
  clearUploads: () => set({ uploads: [] }),
}))
