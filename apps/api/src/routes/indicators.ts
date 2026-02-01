import { Router, Request, Response } from 'express';
import { getClickHouseClient } from '../services/clickhouse';
import { escapeSQL, parseLimit } from '../utils/helpers';

const router = Router();

const VALID_INDICATORS = [
  'sma_5', 'sma_10', 'sma_20', 'sma_50', 'sma_100', 'sma_200',
  'ema_5', 'ema_10', 'ema_12', 'ema_20', 'ema_26', 'ema_50',
  'macd', 'macd_signal', 'macd_histogram',
  'rsi_6', 'rsi_14', 'rsi_21',
  'stoch_k', 'stoch_d',
  'bb_upper', 'bb_middle', 'bb_lower',
  'atr_14', 'adx',
  'obv', 'vwap',
];

/**
 * Get technical indicators for a symbol
 */
router.get('/:symbol', async (req: Request, res: Response) => {
  try {
    const { symbol } = req.params;
    const {
      indicators = 'rsi_14,macd,bb_upper,bb_lower',
      from,
      to,
      limit,
    } = req.query;

    const escapedSymbol = escapeSQL(symbol);
    const parsedLimit = parseLimit(limit as string, 1000);

    const indicatorList = (indicators as string).split(',').map((i) => i.trim());
    const selectedIndicators = indicatorList.filter((i) => VALID_INDICATORS.includes(i));

    if (selectedIndicators.length === 0) {
      res.status(400).json({ error: 'No valid indicators specified' });
      return;
    }

    let query = `
      SELECT 
        timestamp,
        ${selectedIndicators.join(', ')}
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

    const data = await result.json() as Record<string, string>[];

    const indicatorData = data.map((row: Record<string, string>) => {
      const transformed: Record<string, number | null> = {
        time: new Date(row['timestamp']).getTime() / 1000,
      };
      selectedIndicators.forEach((ind) => {
        const value = row[ind];
        transformed[ind] = value !== null && value !== undefined ? parseFloat(value) : null;
      });
      return transformed;
    });

    res.json(indicatorData);
  } catch (error) {
    res.status(500).json({ error: (error as Error).message });
  }
});

export default router;
