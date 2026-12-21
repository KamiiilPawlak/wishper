import { usePlayerStore } from '@/stores/playerStore'

afterEach(() => {
  usePlayerStore.getState().reset()
})

test('sets the active recording and resets playback state', () => {
  usePlayerStore.getState().setCurrentTime(42)
  usePlayerStore.getState().play()

  usePlayerStore.getState().setActiveRecording('rec-1')

  expect(usePlayerStore.getState()).toMatchObject({
    activeRecordingId: 'rec-1',
    isPlaying: false,
    currentTime: 0,
    duration: 0,
  })
})

test('play and pause update isPlaying', () => {
  usePlayerStore.getState().play()
  expect(usePlayerStore.getState().isPlaying).toBe(true)

  usePlayerStore.getState().pause()
  expect(usePlayerStore.getState().isPlaying).toBe(false)
})

test('toggle flips isPlaying', () => {
  expect(usePlayerStore.getState().isPlaying).toBe(false)

  usePlayerStore.getState().toggle()
  expect(usePlayerStore.getState().isPlaying).toBe(true)

  usePlayerStore.getState().toggle()
  expect(usePlayerStore.getState().isPlaying).toBe(false)
})

test('setCurrentTime and setDuration update playback progress', () => {
  usePlayerStore.getState().setCurrentTime(12)
  usePlayerStore.getState().setDuration(120)

  expect(usePlayerStore.getState().currentTime).toBe(12)
  expect(usePlayerStore.getState().duration).toBe(120)
})

test('reset restores the initial state', () => {
  usePlayerStore.getState().setActiveRecording('rec-1')
  usePlayerStore.getState().play()
  usePlayerStore.getState().setCurrentTime(10)
  usePlayerStore.getState().setDuration(100)

  usePlayerStore.getState().reset()

  expect(usePlayerStore.getState()).toMatchObject({
    activeRecordingId: null,
    isPlaying: false,
    currentTime: 0,
    duration: 0,
  })
})
