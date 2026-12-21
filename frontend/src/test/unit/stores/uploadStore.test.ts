import { useUploadStore } from '@/stores/uploadStore'

afterEach(() => {
  useUploadStore.getState().clearUploads()
})

test('adds an upload', () => {
  useUploadStore.getState().addUpload({ id: '1', filename: 'meeting.mp3', status: 'uploading' })
  expect(useUploadStore.getState().uploads).toEqual([
    { id: '1', filename: 'meeting.mp3', status: 'uploading' },
  ])
})

test('updates an existing upload by id', () => {
  useUploadStore.getState().addUpload({ id: '1', filename: 'meeting.mp3', status: 'uploading' })
  useUploadStore.getState().updateUpload('1', { status: 'success' })

  expect(useUploadStore.getState().uploads[0]).toEqual({
    id: '1',
    filename: 'meeting.mp3',
    status: 'success',
  })
})

test('removes an upload by id', () => {
  useUploadStore.getState().addUpload({ id: '1', filename: 'meeting.mp3', status: 'uploading' })
  useUploadStore.getState().addUpload({ id: '2', filename: 'notes.wav', status: 'uploading' })

  useUploadStore.getState().removeUpload('1')

  expect(useUploadStore.getState().uploads.map((upload) => upload.id)).toEqual(['2'])
})

test('clears all uploads', () => {
  useUploadStore.getState().addUpload({ id: '1', filename: 'meeting.mp3', status: 'uploading' })
  useUploadStore.getState().clearUploads()

  expect(useUploadStore.getState().uploads).toEqual([])
})
