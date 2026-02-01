/**
 * Application configuration and constants
 */

export const API_BASE = '/api';

export const MARKETS: Record<string, { name: string; suffix: string }> = {
  US: { name: 'US (NYSE/NASDAQ)', suffix: '' },
  NSE: { name: 'NSE India', suffix: '.NS' },
  BSE: { name: 'BSE India', suffix: '.BO' },
  LSE: { name: 'London Stock Exchange', suffix: '.L' },
  TSE: { name: 'Tokyo Stock Exchange', suffix: '.T' },
  HKEX: { name: 'Hong Kong Exchange', suffix: '.HK' },
};

export const POPULAR_STOCKS: Record<string, string[]> = {
  US: ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'META', 'NVDA'],
  NSE: ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN', 'WIPRO'],
  BSE: ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK'],
};

export const DATA_LIMIT_OPTIONS = [100, 250, 500, 1000, 2000];
