export interface Holding {
  symbol: string
  name: string
  asset_type: string
  quantity: number
  cost_basis: number
  currency: string
  confidence?: number | null
  current_price?: number | null
  market_value?: number | null
  pnl?: number | null
}

export interface Totals {
  invested: number
  market_value: number
  pnl: number
}

export interface AllocationItem {
  symbol: string
  name: string
  asset_type: string
  allocation_pct: number
}

export interface AnalysisResult {
  generated_at: string
  holdings: Holding[]
  totals: Totals
  allocation: AllocationItem[]
  warnings: string[]
  recommendations: string
}
