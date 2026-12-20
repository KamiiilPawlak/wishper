import { fireEvent, render, screen } from '@testing-library/react'
import AudioDropzone from './AudioDropzone'

function createFile(name: string, sizeInBytes: number, type: string) {
  const file = new File(['x'], name, { type })
  Object.defineProperty(file, 'size', { value: sizeInBytes })
  return file
}

test('renders drop instructions and max size', () => {
  render(<AudioDropzone maxSizeMb={500} />)
  expect(screen.getByText(/maks. 500 MB/i)).toBeInTheDocument()
})

test('accepts a valid audio file via the file input', () => {
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('meeting.mp3', 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  expect(onFileSelected).toHaveBeenCalledWith(file)
  expect(screen.queryByRole('alert')).not.toBeInTheDocument()
})

test('rejects a non-audio file', () => {
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('notes.txt', 1024, 'text/plain')
  fireEvent.change(input, { target: { files: [file] } })

  expect(onFileSelected).not.toHaveBeenCalled()
  expect(screen.getByRole('alert')).toHaveTextContent(/tylko pliki audio/i)
})

test('rejects a file larger than the configured max size', () => {
  const onFileSelected = jest.fn()
  render(<AudioDropzone maxSizeMb={1} onFileSelected={onFileSelected} />)

  const input = screen.getByLabelText(/dodaj plik audio/i).querySelector('input')!
  const file = createFile('big.mp3', 2 * 1024 * 1024, 'audio/mpeg')
  fireEvent.change(input, { target: { files: [file] } })

  expect(onFileSelected).not.toHaveBeenCalled()
  expect(screen.getByRole('alert')).toHaveTextContent(/przekracza maksymalny rozmiar 1 MB/i)
})

test('accepts a dropped file', () => {
  const onFileSelected = jest.fn()
  render(<AudioDropzone onFileSelected={onFileSelected} />)

  const dropzone = screen.getByLabelText(/dodaj plik audio/i)
  const file = createFile('meeting.wav', 1024, 'audio/wav')
  fireEvent.drop(dropzone, { dataTransfer: { files: [file] } })

  expect(onFileSelected).toHaveBeenCalledWith(file)
})
