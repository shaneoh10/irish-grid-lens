import { render, screen } from '@testing-library/react'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import { useCurrentMix } from '../hooks/useGrid'
import type { MixSnapshot } from '../types/api'
import { MixPieChart } from './MixPieChart'

vi.mock('../hooks/useGrid')

const mockMix = (state: object) =>
  vi.mocked(useCurrentMix).mockReturnValue(state as ReturnType<typeof useCurrentMix>)

const snapshot: MixSnapshot = {
  time: '2026-12-08T11:45:00Z',
  renewable_percent: 30,
  shares: [
    { fuel: 'renewables', value: 30, percent: 30 },
    { fuel: 'gas', value: 70, percent: 70 },
    { fuel: 'net_import', value: -20, percent: 0 },
  ],
}

describe('MixPieChart', () => {
  beforeEach(() => {
    vi.resetAllMocks()
  })

  it('shows a loading message', () => {
    mockMix({ isPending: true, isError: false, data: undefined })
    render(<MixPieChart />)
    expect(screen.getByText(/loading/i)).toBeInTheDocument()
  })

  it('shows an error message', () => {
    mockMix({ isPending: false, isError: true, data: undefined })
    render(<MixPieChart />)
    expect(screen.getByText(/couldn't load/i)).toBeInTheDocument()
  })

  it('lists each fuel with its percentage and hides 0% slices', () => {
    mockMix({ isPending: false, isError: false, data: snapshot })
    render(<MixPieChart />)

    expect(screen.getByText('Renewables 30.0%')).toBeInTheDocument()
    expect(screen.getByText('Gas 70.0%')).toBeInTheDocument()
    expect(screen.queryByText(/net import/i)).not.toBeInTheDocument()
  })
})
