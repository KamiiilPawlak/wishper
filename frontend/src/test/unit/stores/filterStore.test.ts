import { useFilterStore } from '@/stores/filterStore'

afterEach(() => {
  useFilterStore.getState().reset()
})

test('defaults to showing all statuses with an empty search query', () => {
  expect(useFilterStore.getState().statusFilter).toBe('all')
  expect(useFilterStore.getState().searchQuery).toBe('')
})

test('sets the status filter', () => {
  useFilterStore.getState().setStatusFilter('COMPLETED')
  expect(useFilterStore.getState().statusFilter).toBe('COMPLETED')
})

test('sets the search query', () => {
  useFilterStore.getState().setSearchQuery('meeting')
  expect(useFilterStore.getState().searchQuery).toBe('meeting')
})

test('reset restores the defaults', () => {
  useFilterStore.getState().setStatusFilter('FAILED')
  useFilterStore.getState().setSearchQuery('meeting')

  useFilterStore.getState().reset()

  expect(useFilterStore.getState().statusFilter).toBe('all')
  expect(useFilterStore.getState().searchQuery).toBe('')
})
