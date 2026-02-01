import { Router, Request, Response } from 'express';
import { getClickHouseClient } from '../services/clickhouse';
import { escapeSQL, parseLimit } from '../utils/helpers';

const router = Router();

interface CandleRow {
  timestamp: string;
  open: string;
  high: string;
  low: string;
  close: string;
  volume: string;
}

/**
 * Get OHLCV candlestick data for a symbol
 */
router.get('/:symbol', async (req: Request, res: Response) => {
  try {
    const { symbol } = req.params;
    const { from, to, limit } = req.query;

    const escapedSymbol = escapeSQL(symbol);
    const parsedLimit = parseLimit(limit as string, 1000);

    let query = `
      SELECT 
        timestamp,
        open,
        high,
        low,
        close,
        volume
      FROM stock_data_1min
      WHERE symbol = '${escapedSymbol}'
    `;

    if (from) {
      query += ` AND timestamp >= parseDateTimeBestEffort('${escapeSQL(from as string)}')`;
    }
    if (to) {
      query += ` AND timestamp <= parseDateTimeBestEffort('${escapeSQL(to as string)}')`;
    }

    query += ` ORDER BY timestamp ASC LIMIT ${parsedLimit}`;

    const client = getClickHouseClient();
    const result = await client.query({
      query,
      format: 'JSONEachRow',
    });

    const data = await result.json() as CandleRow[];

    // Transform to lightweight-charts format
    const candles = data.map((row: CandleRow) => ({
      time: new Date(row.timestamp).getTime() / 1000,
      open: parseFloat(row.open),
      high: parseFloat(row.high),
      low: parseFloat(row.low),
      close: parseFloat(row.close),
      volume: parseInt(row.volume, 10),
    }));

    res.json(candles);
  } catch (error) {
    res.status(500).json({ error: (error as Error).message });
  }
});

export default router;
