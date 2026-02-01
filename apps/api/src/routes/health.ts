import { Router, Request, Response } from 'express';
import { checkConnection } from '../services/clickhouse';

const router = Router();

router.get('/', async (req: Request, res: Response) => {
  try {
    const dbConnected = await checkConnection();
    res.json({
      status: dbConnected ? 'ok' : 'degraded',
      database: dbConnected ? 'connected' : 'disconnected',
      timestamp: new Date().toISOString(),
    });
  } catch (error) {
    res.status(500).json({ status: 'error', message: (error as Error).message });
  }
});

export default router;
