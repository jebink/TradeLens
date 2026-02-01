/**
 * Market definitions for stock exchanges
 */
export interface Market {
  name: string;
  suffix: string;
}

export const MARKETS: Record<string, Market> = {
  US: { name: 'US (NYSE/NASDAQ)', suffix: '' },
  NSE: { name: 'NSE India', suffix: '.NS' },
  BSE: { name: 'BSE India', suffix: '.BO' },
  LSE: { name: 'London Stock Exchange', suffix: '.L' },
  TSE: { name: 'Tokyo Stock Exchange', suffix: '.T' },
  HKEX: { name: 'Hong Kong Exchange', suffix: '.HK' },
  ASX: { name: 'Australian Stock Exchange', suffix: '.AX' },
  TSX: { name: 'Toronto Stock Exchange', suffix: '.TO' },
  XETRA: { name: 'Deutsche Börse', suffix: '.DE' },
  EURONEXT: { name: 'Euronext Paris', suffix: '.PA' },
  SGX: { name: 'Singapore Exchange', suffix: '.SI' },
  KRX: { name: 'Korea Exchange', suffix: '.KS' },
};

export const POPULAR_STOCKS: Record<string, string[]> = {
  US: ['AAPL', 'GOOGL', 'MSFT', 'TSLA', 'AMZN', 'META', 'NVDA'],
  NSE: ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK', 'SBIN', 'WIPRO'],
  BSE: ['RELIANCE', 'TCS', 'INFY', 'HDFCBANK', 'ICICIBANK'],
};

/**
 * Get Yahoo Finance compatible symbol
 */
export function getYahooSymbol(symbol: string, marketCode: string): string {
  const market = MARKETS[marketCode.toUpperCase()];
  if (!market) {
    throw new Error(`Unknown market: ${marketCode}`);
  }
  return `${symbol.toUpperCase()}${market.suffix}`;
}
