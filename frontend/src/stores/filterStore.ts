import { create } from 'zustand'
import type { RecordingStatus } from '@/lib/api'

export type StatusFilter = RecordingStatus | 'all'

interface FilterState {
  statusFilter: StatusFilter
  searchQuery: string
  setStatusFilter: (status: StatusFilter) => void
  setSearchQuery: (query: string) => void
  reset: () => void
}

const initialState = {
  statusFilter: 'all',
  searchQuery: '',
} satisfies Partial<FilterState>

export const useFilterStore = create<FilterState>((set) => ({
  ...initialState,
  setStatusFilter: (statusFilter) => set({ statusFilter }),
  setSearchQuery: (searchQuery) => set({ searchQuery }),
  reset: () => set(initialState),
}))
