import { uploadRecording } from '@/lib/api'

function mockFetch(response: Partial<Response> = {}) {
  const fetchMock = jest.fn().mockResolvedValue({ ok: true, status: 202, ...response })
  global.fetch = fetchMock as unknown as typeof fetch
  return fetchMock
}

test('posts the file as multipart/form-data without setting Content-Type manually', async () => {
  const fetchMock = mockFetch()
  const file = new File(['audio'], 'meeting.mp3', { type: 'audio/mpeg' })

  await uploadRecording(file)

  expect(fetchMock).toHaveBeenCalledTimes(1)
  const [url, init] = fetchMock.mock.calls[0]
  expect(url).toMatch(/\/api\/v1\/recordings$/)
  expect(init.method).toBe('POST')
  expect(init.body).toBeInstanceOf(FormData)
  expect(init.body.get('file')).toBe(file)
  expect(init.headers).toBeUndefined()
})
