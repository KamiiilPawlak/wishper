import { fireEvent, render, screen, within } from '@testing-library/react'
import Header from '@/components/layout/Header'

const navLabels = ['Nagrania', 'Przetwarzanie', 'Studio', 'Ustawienia']

test('renders the logo', () => {
  render(<Header />)
  expect(screen.getAllByAltText('Wishper')[0]).toBeInTheDocument()
})

test('renders a link for every navigation item', () => {
  render(<Header />)
  navLabels.forEach((label) => {
    expect(screen.getAllByRole('link', { name: label })[0]).toHaveAttribute(
      'href',
      expect.stringMatching(/^\//),
    )
  })
})

test('renders an upload action', () => {
  render(<Header />)
  expect(screen.getAllByRole('button', { name: /wgraj/i }).length).toBeGreaterThan(0)
})

test('mobile menu is closed by default and opens via the burger button', () => {
  render(<Header />)
  expect(screen.queryByRole('dialog')).not.toBeInTheDocument()

  fireEvent.click(screen.getByRole('button', { name: /otwórz menu/i }))

  const dialog = screen.getByRole('dialog')
  navLabels.forEach((label) => {
    expect(within(dialog).getByRole('link', { name: label })).toBeInTheDocument()
  })
  expect(within(dialog).getByRole('button', { name: /wgraj nagranie/i })).toBeInTheDocument()
})

test('mobile menu header shows only the logo and a single close button', () => {
  render(<Header />)
  fireEvent.click(screen.getByRole('button', { name: /otwórz menu/i }))
  const dialog = screen.getByRole('dialog')

  expect(within(dialog).queryByText(/^menu$/i)).not.toBeInTheDocument()
  expect(within(dialog).getAllByRole('button', { name: /close/i })).toHaveLength(1)
})

test('mobile menu closes when its upload action is clicked', () => {
  render(<Header />)
  fireEvent.click(screen.getByRole('button', { name: /otwórz menu/i }))
  const dialog = screen.getByRole('dialog')

  fireEvent.click(within(dialog).getByRole('button', { name: /wgraj nagranie/i }))

  expect(screen.queryByRole('dialog')).not.toBeInTheDocument()
})
