import type { MixSnapshot, SeriesName, SeriesResponse } from '../types/api'

async function getJson<T>(path: string): Promise<T> {
  const response = await fetch(`/api${path}`)
  if (!response.ok) {
    throw new Error(`API request failed (${response.status}): ${path}`)
  }
  return (await response.json()) as T
}

export const api = {
  currentMix: () => getJson<MixSnapshot>('/mix/current'),
  series: (name: SeriesName) => getJson<SeriesResponse>(`/series/${name}`),
}
