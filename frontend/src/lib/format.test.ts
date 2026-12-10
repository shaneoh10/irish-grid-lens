import { describe, expect, it } from 'vitest'

import { formatClock } from './format'

describe('formatClock', () => {
  it('shows UTC times as-is in winter (Irish time equals UTC)', () => {
    expect(formatClock('2026-12-06T00:15:00Z')).toContain('00:15')
  })

  it('shifts one hour ahead in summer (Irish Summer Time)', () => {
    expect(formatClock('2026-07-15T17:00:00Z')).toContain('18:00')
  })
})
