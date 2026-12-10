import { useQuery } from '@tanstack/react-query'

import { api } from '../api/client'
import type { SeriesName } from '../types/api'

// Data lands every 15 minutes, so polling more often than this is wasted effort
const REFRESH_MS = 5 * 60 * 1000

export function useCurrentMix() {
  return useQuery({
    queryKey: ['mix', 'current'],
    queryFn: api.currentMix,
    refetchInterval: REFRESH_MS,
  })
}

export function useSeries(name: SeriesName) {
  return useQuery({
    queryKey: ['series', name],
    queryFn: () => api.series(name),
    refetchInterval: REFRESH_MS,
  })
}
