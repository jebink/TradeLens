import axios from 'axios';
import { API_BASE } from '../config/constants';
import type { Candle, StockSummary } from '../types';

const api = axios.create({
  baseURL: API_BASE,
});

export async function checkHealth(): Promise<boolean> {
  try {
    await api.get('/health');
    return true;
  } catch {
    return false;
  }
}

export async function fetchSymbols(): Promise<string[]> {
  const { data } = await api.get<string[]>('/symbols');
  return data;
}

export async function fetchCandles(symbol: string, limit: number): Promise<Candle[]> {
  const { data } = await api.get<Candle[]>(`/candles/${symbol}`, {
    params: { limit },
  });
  return data;
}

export async function fetchSummary(symbol: string): Promise<StockSummary> {
  const { data } = await api.get<StockSummary>(`/summary/${symbol}`);
  return data;
}

export default api;
