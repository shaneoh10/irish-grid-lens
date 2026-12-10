export interface Point {
  time: string
  value: number
}

export interface SeriesResponse {
  name: string
  unit: string
  points: Point[]
}

export interface MixShare {
  fuel: string
  value: number
  percent: number
}

export interface MixSnapshot {
  time: string
  shares: MixShare[]
  renewable_percent: number
}

export type SeriesName = 'demand' | 'forecast' | 'wind' | 'solar' | 'co2'
