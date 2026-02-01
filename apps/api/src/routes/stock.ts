import { Router, Request, Response } from 'express';
import { getClickHouseClient } from '../services/clickhouse';
import { escapeSQL, parseLimit } from '../utils/helpers';

const router = Router();

/**
 * Get full stock data with all columns
 */
router.get('/:symbol', async (req: Request, res: Response) => {
  try {
    const { symbol } = req.params;
    const { limit } = req.query;

    const escapedSymbol = escapeSQL(symbol);
    const parsedLimit = parseLimit(limit as string, 500);

    const query = `
      SELECT *
      FROM stock_data_1min
      WHERE symbol = '${escapedSymbol}'
      ORDER BY timestamp DESC
      LIMIT ${parsedLimit}
    `;

    const client = getClickHouseClient();
    const result = await client.query({
      query,
      format: 'JSONEachRow',
    });

    const data = await result.json<Record<string, unknown>[]>();
    res.json(data.reverse()); // Chronological order
  } catch (error) {
    res.status(500).json({ error: (error as Error).message });
  }
});

export default router;
