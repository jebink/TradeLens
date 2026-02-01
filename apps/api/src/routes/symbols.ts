import { Router, Request, Response } from 'express';
import { getClickHouseClient } from '../services/clickhouse';

const router = Router();

/**
 * Get list of available symbols from database
 */
router.get('/', async (req: Request, res: Response) => {
  try {
    const client = getClickHouseClient();
    const result = await client.query({
      query: 'SELECT DISTINCT symbol FROM stock_data_1min ORDER BY symbol',
      format: 'JSONEachRow',
    });
    const symbols = await result.json() as { symbol: string }[];
    res.json(symbols.map((row: { symbol: string }) => row.symbol));
  } catch (error) {
    res.status(500).json({ error: (error as Error).message });
  }
});

export default router;
