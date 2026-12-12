import { describe, expect, it } from 'vitest'

import { mergeSeries } from './series'

describe('mergeSeries', () => {
  it('combines series on matching timestamps and sorts by time', () => {
    const rows = mergeSeries({
      wind: [
        { time: '2026-12-08T10:15:00Z', value: 300 },
        { time: '2026-12-08T10:00:00Z', value: 200 },
      ],
      solar: [{ time: '2026-12-08T10:00:00Z', value: 50 }],
    })

    expect(rows).toEqual([
      { time: '2026-12-08T10:00:00Z', wind: 200, solar: 50 },
      { time: '2026-12-08T10:15:00Z', wind: 300 },
    ])
  })

  it('handles missing series', () => {
    expect(mergeSeries({ wind: undefined })).toEqual([])
  })
})
