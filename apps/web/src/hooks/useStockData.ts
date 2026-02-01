import { useState, useCallback } from 'react';
import { fetchCandles, fetchSummary } from '../services/api';
import { MARKETS } from '../config/constants';
import type { Candle, VolumeData, StockSummary } from '../types';

interface UseStockDataReturn {
  candleData: Candle[];
  volumeData: VolumeData[];
  summary: StockSummary | null;
  loading: boolean;
  error: string | null;
  loadData: (symbol: string, market: string, limit: number) => Promise<void>;
}

export function useStockData(): UseStockDataReturn {
  const [candleData, setCandleData] = useState<Candle[]>([]);
  const [volumeData, setVolumeData] = useState<VolumeData[]>([]);
  const [summary, setSummary] = useState<StockSummary | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadData = useCallback(async (symbol: string, market: string, limit: number) => {
    setLoading(true);
    setError(null);

    try {
      const suffix = MARKETS[market]?.suffix || '';
      const fullSymbol = `${symbol.toUpperCase()}${suffix}`;

      const candles = await fetchCandles(fullSymbol, limit);

      if (candles.length === 0) {
        setError(`No data found for ${fullSymbol}. Fetch data using the Python pipeline first.`);
        setCandleData([]);
        setVolumeData([]);
        return;
      }

      setCandleData(candles);
      setVolumeData(candles.map((c) => ({ time: c.time, value: c.volume })));

      const summaryData = await fetchSummary(fullSymbol);
      setSummary(summaryData);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Unknown error';
      setError(message);
      setCandleData([]);
      setVolumeData([]);
    } finally {
      setLoading(false);
    }
  }, []);

  return { candleData, volumeData, summary, loading, error, loadData };
}
