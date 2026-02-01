import express from 'express';
import cors from 'cors';
import { config } from './config';
import routes from './routes';
import { errorHandler } from './middleware/errorHandler';

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// API Routes
app.use('/api', routes);

// Error handling
app.use(errorHandler);

// Start server
app.listen(config.port, () => {
  console.log(`🚀 TradeLens API running on http://localhost:${config.port}`);
  console.log(`📊 Endpoints:`);
  console.log(`   GET /api/health - Health check`);
  console.log(`   GET /api/markets - Get available markets`);
  console.log(`   GET /api/symbols - Get available symbols`);
  console.log(`   GET /api/candles/:symbol - Get OHLCV data`);
  console.log(`   GET /api/indicators/:symbol - Get technical indicators`);
  console.log(`   GET /api/stock/:symbol - Get full stock data`);
  console.log(`   GET /api/summary/:symbol - Get stock summary`);
});
