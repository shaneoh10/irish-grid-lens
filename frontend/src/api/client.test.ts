import { afterEach, describe, expect, it, vi } from 'vitest'

import { api } from './client'

afterEach(() => {
  vi.unstubAllGlobals()
})

describe('api client', () => {
  it('requests the right path and returns the JSON', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({ name: 'wind', unit: 'MW', points: [] }),
    })
    vi.stubGlobal('fetch', fetchMock)

    const result = await api.series('wind')

    expect(fetchMock).toHaveBeenCalledWith('/api/series/wind')
    expect(result.name).toBe('wind')
  })

  it('throws when the API returns an error status', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 500 }))

    await expect(api.currentMix()).rejects.toThrow(/500/)
  })
})
