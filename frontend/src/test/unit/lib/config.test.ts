test('exposes a non-empty API base URL', async () => {
  const { API_BASE_URL } = await import('@/lib/config')
  expect(typeof API_BASE_URL).toBe('string')
  expect(API_BASE_URL.length).toBeGreaterThan(0)
})

test('falls back to localhost:8000 when VITE_API_BASE_URL is unset', async () => {
  jest.resetModules()
  const previous = process.env.VITE_API_BASE_URL
  delete process.env.VITE_API_BASE_URL

  const { API_BASE_URL } = await import('@/lib/config')
  expect(API_BASE_URL).toBe('http://localhost:8000')

  process.env.VITE_API_BASE_URL = previous
})
