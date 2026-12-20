import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import AudioDropzone from '@/components/upload/AudioDropzone'

function createFile(name: string, sizeInBytes: number, type: string) {
  const file = new File(['x'], name, { type })
  Object.defineProperty(file, 'size', { value: sizeInBytes })
  return file
}

function mockFetch(response: Partial<Response>) {
  const fetchMock = jest.fn().mockResolvedValue(response)
  global.fetch = fetchMock as unknown as typeof fetch
  return fetchMock
}

afterEach(() => {
  jest.restoreAllMocks()
})

test('renders drop instructions and max size', () => {
  render(<AudioDropzone maxSizeMb={500} />)
  expect(screen.getByText(/maks. 500 MB/i)).toBeInTheDocument()
})

test('uploads a valid audio file and reports success', async () => {
  const fetchMock = mockFetch({ ok: true, status: 202 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('meeting.mp3', 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  await waitFor(() => expect(onFileSelected).toHaveBeenCalledWith(file))
  expect(fetchMock).toHaveBeenCalledTimes(1)
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
})

test('rejects a non-audio file without calling the API', () => {
  const fetchMock = mockFetch({ ok: true, status: 202 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('notes.txt', 1024, 'text/plain')
  fireEvent.change(input, { target: { files: [file] } })

  expect(onFileSelected).not.toHaveBeenCalled()
  expect(fetchMock).not.toHaveBeenCalled()
  expect(screen.getByRole('alert')).toHaveTextContent(/tylko pliki audio/i)
})

test('rejects a file larger than the configured max size without calling the API', () => {
  const fetchMock = mockFetch({ ok: true, status: 202 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone maxSizeMb={1} onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('big.mp3', 2 * 1024 * 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  expect(onFileSelected).not.toHaveBeenCalled()
  expect(fetchMock).not.toHaveBeenCalled()
  expect(screen.getByRole('alert')).toHaveTextContent(/przekracza maksymalny rozmiar 1 MB/i)
})

test('shows a server error when the file exceeds the server-side limit (413)', async () => {
  mockFetch({ ok: false, status: 413 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('huge.mp3', 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  await waitFor(() =>
    expect(screen.getByRole('alert')).toHaveTextContent(
      /przekracza maksymalny rozmiar dozwolony przez serwer/i,
    ),
  )
  expect(onFileSelected).not.toHaveBeenCalled()
})

test('shows a generic error when the upload fails unexpectedly', async () => {
  mockFetch({ ok: false, status: 500 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('meeting.mp3', 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  await waitFor(() =>
    expect(screen.getByRole('alert')).toHaveTextContent(/nie udało się przesłać pliku/i),
  )
  expect(onFileSelected).not.toHaveBeenCalled()
})

test('shows a connection error when the request throws', async () => {
  global.fetch = jest.fn().mockRejectedValue(new Error('network down')) as unknown as typeof fetch
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('meeting.mp3', 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  await waitFor(() =>
    expect(screen.getByRole('alert')).toHaveTextContent(/nie udało się połączyć z serwerem/i),
  )
  expect(onFileSelected).not.toHaveBeenCalled()
})

test('uploads a dropped file', async () => {
  const fetchMock = mockFetch({ ok: true, status: 202 })
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const dropzone = screen.getByLabelText(/dodaj plik audio/i)
  const file = createFile('meeting.wav', 1024, 'audio/wav')
  fireEvent.drop(dropzone, { dataTransfer: { files: [file] } })

  await waitFor(() => expect(onFileSelected).toHaveBeenCalledWith(file))
  expect(fetchMock).toHaveBeenCalledTimes(1)
})
