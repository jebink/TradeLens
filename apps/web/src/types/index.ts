/**
 * Type definitions for TradeLens Web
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

export interface Market {
  name: string;
  suffix: string;
}

export interface PriceChange {
  change: number;
  changePercent: number;
  isUp: boolean;
}
