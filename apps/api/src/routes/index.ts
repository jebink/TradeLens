import { Router } from 'express';
import healthRouter from './health';
import marketsRouter from './markets';
import symbolsRouter from './symbols';
import candlesRouter from './candles';
import indicatorsRouter from './indicators';
import stockRouter from './stock';
import summaryRouter from './summary';

const router = Router();

router.use('/health', healthRouter);
router.use('/markets', marketsRouter);
router.use('/symbols', symbolsRouter);
router.use('/candles', candlesRouter);
router.use('/indicators', indicatorsRouter);
router.use('/stock', stockRouter);
router.use('/summary', summaryRouter);

export default router;
