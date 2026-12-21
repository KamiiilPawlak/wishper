import { create } from 'zustand'

interface PlayerState {
  activeRecordingId: string | null
  isPlaying: boolean
  currentTime: number
  duration: number
  setActiveRecording: (recordingId: string | null) => void
  play: () => void
  pause: () => void
  toggle: () => void
  setCurrentTime: (time: number) => void
  setDuration: (duration: number) => void
  reset: () => void
}

const initialState = {
  activeRecordingId: null,
  isPlaying: false,
  currentTime: 0,
  duration: 0,
} satisfies Partial<PlayerState>

export const usePlayerStore = create<PlayerState>((set, get) => ({
  ...initialState,
  setActiveRecording: (recordingId) =>
    set({ activeRecordingId: recordingId, isPlaying: false, currentTime: 0, duration: 0 }),
  play: () => set({ isPlaying: true }),
  pause: () => set({ isPlaying: false }),
  toggle: () => set({ isPlaying: !get().isPlaying }),
  setCurrentTime: (time) => set({ currentTime: time }),
  setDuration: (duration) => set({ duration }),
  reset: () => set(initialState),
}))
