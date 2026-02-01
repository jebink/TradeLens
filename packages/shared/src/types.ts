/**
 * Shared TypeScript types for TradeLens
 */

export interface Candle {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface VolumeData {
  time: number;
  value: number;
}

export interface StockSummary {
  symbol: string;
  last_update: string;
  total_records: number;
  first_record: string;
  last_close: number;
  last_open: number;
  last_high: number;
  last_low: number;
  last_volume: number;
  last_rsi: number | null;
  last_macd: number | null;
}

export interface IndicatorData {
  time: number;
  [key: string]: number | null;
}

export const VALID_INDICATORS = [
  'sma_5', 'sma_10', 'sma_20', 'sma_50', 'sma_100', 'sma_200',
  'ema_5', 'ema_10', 'ema_12', 'ema_20', 'ema_26', 'ema_50',
  'macd', 'macd_signal', 'macd_histogram',
  'rsi_6', 'rsi_14', 'rsi_21',
  'stoch_k', 'stoch_d',
  'bb_upper', 'bb_middle', 'bb_lower',
  'atr_14', 'adx',
  'obv', 'vwap',
] as const;

export type ValidIndicator = typeof VALID_INDICATORS[number];
