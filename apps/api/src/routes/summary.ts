import { Router, Request, Response } from 'express';
import { getClickHouseClient } from '../services/clickhouse';
import { escapeSQL } from '../utils/helpers';

const router = Router();

/**
 * Get latest data summary for a symbol
 */
router.get('/:symbol', async (req: Request, res: Response) => {
  try {
    const { symbol } = req.params;
    const escapedSymbol = escapeSQL(symbol);

    const query = `
      SELECT 
        symbol,
        max(timestamp) as last_update,
        count() as total_records,
        min(timestamp) as first_record,
        argMax(close, timestamp) as last_close,
        argMax(open, timestamp) as last_open,
        argMax(high, timestamp) as last_high,
        argMax(low, timestamp) as last_low,
        argMax(volume, timestamp) as last_volume,
        argMax(rsi_14, timestamp) as last_rsi,
        argMax(macd, timestamp) as last_macd
      FROM stock_data_1min
      WHERE symbol = '${escapedSymbol}'
      GROUP BY symbol
    `;

    const client = getClickHouseClient();
    const result = await client.query({
      query,
      format: 'JSONEachRow',
    });

    const data = await result.json<Record<string, unknown>[]>();

    if (data.length === 0) {
      res.status(404).json({ error: 'Symbol not found' });
      return;
    }

    res.json(data[0]);
  } catch (error) {
    res.status(500).json({ error: (error as Error).message });
  }
});

export default router;
