import { create } from 'zustand'
import type { Analysis } from './types'

type Store = {
  analysis: Analysis | null
  selectedId: string | null
  query: string
  loading: boolean
  error: string | null
  cycleHighlight: boolean
  viewMode: 'file' | 'function'
  setAnalysis: (analysis: Analysis) => void
  select: (id: string | null) => void
  setQuery: (query: string) => void
  setLoading: (loading: boolean) => void
  setError: (error: string | null) => void
  toggleCycles: () => void
  setViewMode: (viewMode: 'file' | 'function') => void
}

export const useAppStore = create<Store>((set) => ({
  analysis: null,
  selectedId: null,
  query: '',
  loading: false,
  error: null,
  cycleHighlight: true,
  viewMode: 'file',
  setAnalysis: (analysis) => set({
    analysis,
    selectedId: analysis.nodes[0]?.id ?? null,
    error: null,
    viewMode: 'file',
  }),
  select: (selectedId) => set({ selectedId }),
  setQuery: (query) => set({ query }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error }),
  toggleCycles: () => set((state) => ({ cycleHighlight: !state.cycleHighlight })),
  setViewMode: (viewMode) => set((state) => {
    if (!state.analysis) return { viewMode }
    let selectedId = state.selectedId
    if (viewMode === 'function') {
      if (!selectedId || !selectedId.includes('::')) {
        selectedId = state.analysis.functions[0]?.id ?? null
      }
    } else {
      if (!selectedId || selectedId.includes('::')) {
        selectedId = state.analysis.nodes[0]?.id ?? null
      }
    }
    return { viewMode, selectedId }
  }),
}))


