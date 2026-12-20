import { render, screen } from '@testing-library/react'
import App from '@/app/App'

test('renders the home page heading and call to action', () => {
  render(<App />)
  expect(screen.getByRole('heading', { name: /twoje nagrania/i })).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /dodaj nagranie/i })).toBeInTheDocument()
})
