import type { Point } from '../types/api'

export interface MergedRow {
  time: string
  [series: string]: number | string | undefined
}

/** Merge several time series into one row per timestamp, ready for a Recharts chart. */
export function mergeSeries(series: Record<string, Point[] | undefined>): MergedRow[] {
  const byTime = new Map<string, MergedRow>()
  for (const [name, points] of Object.entries(series)) {
    for (const point of points ?? []) {
      const row = byTime.get(point.time) ?? { time: point.time }
      row[name] = point.value
      byTime.set(point.time, row)
    }
  }
  return [...byTime.values()].sort((a, b) => a.time.localeCompare(b.time))
}
