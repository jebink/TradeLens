import { Router, Request, Response } from 'express';

const router = Router();

const MARKETS = {
  US: { name: 'US (NYSE/NASDAQ)', suffix: '' },
  NSE: { name: 'NSE India', suffix: '.NS' },
  BSE: { name: 'BSE India', suffix: '.BO' },
  LSE: { name: 'London Stock Exchange', suffix: '.L' },
  TSE: { name: 'Tokyo Stock Exchange', suffix: '.T' },
  HKEX: { name: 'Hong Kong Exchange', suffix: '.HK' },
};

router.get('/', (req: Request, res: Response) => {
  res.json(MARKETS);
});

export default router;
