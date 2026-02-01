import { useState } from 'react';
import { Header } from './components/layout/Header';
import { StatsPanel } from './components/stats/StatsPanel';
import { CandlestickChart } from './components/charts/CandlestickChart';
import { MarketSelector } from './components/controls/MarketSelector';
import { SymbolInput } from './components/controls/SymbolInput';
import { DataLimitSelector } from './components/controls/DataLimitSelector';
import { useApi } from './hooks/useApi';
import { useStockData } from './hooks/useStockData';
import { MARKETS, POPULAR_STOCKS } from './config/constants';
import type { PriceChange } from './types';
import './styles/index.css';

function App() {
  const [symbol, setSymbol] = useState('AAPL');
  const [market, setMarket] = useState('US');
  const [dataLimit, setDataLimit] = useState(500);

  const { apiStatus, availableSymbols } = useApi();
  const { candleData, volumeData, summary, loading, error, loadData } = useStockData();

  const handleMarketChange = (newMarket: string) => {
    setMarket(newMarket);
    const stocks = POPULAR_STOCKS[newMarket] || [];
    if (stocks.length > 0) {
      setSymbol(stocks[0]);
    }
  };

  const handleLoadChart = () => {
    loadData(symbol, market, dataLimit);
  };

  const getFullSymbol = () => {
    const suffix = MARKETS[market]?.suffix || '';
    return `${symbol.toUpperCase()}${suffix}`;
  };

  const getPriceChange = (): PriceChange | null => {
    if (!summary || !summary.last_close || !summary.last_open) return null;
    const change = summary.last_close - summary.last_open;
    const changePercent = (change / summary.last_open) * 100;
    return { change, changePercent, isUp: change >= 0 };
  };

  const priceChange = getPriceChange();

  const formatNumber = (num: number | null | undefined): string => {
    if (num === null || num === undefined) return '-';
    return new Intl.NumberFormat('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(num);
  };

  return (
    <div className="app">
      <Header apiStatus={apiStatus} />

      <main className="main">
        {/* Controls Panel */}
        <div className="controls">
          <MarketSelector market={market} onChange={handleMarketChange} />
          <SymbolInput symbol={symbol} onChange={setSymbol} />
          <DataLimitSelector limit={dataLimit} onChange={setDataLimit} />

          <button
            className="btn btn--primary"
            onClick={handleLoadChart}
            disabled={loading || !symbol}
          >
            {loading ? (
              <>
                <span className="loading__spinner" style={{ width: 16, height: 16 }} />
                Loading...
              </>
            ) : (
              <>📊 Load Chart</>
            )}
          </button>
        </div>

        {/* Quick Symbol Selection */}
        {POPULAR_STOCKS[market] && (
          <div className="indicators-panel">
            <div className="indicators-panel__title">Quick Select</div>
            <div className="indicators-panel__grid">
              {POPULAR_STOCKS[market].map((s) => (
                <span
                  key={s}
                  className={`indicator-tag ${symbol === s ? 'indicator-tag--active' : ''}`}
                  onClick={() => setSymbol(s)}
                >
                  {s}
                </span>
              ))}
              {availableSymbols
                .filter((s) => s.endsWith(MARKETS[market].suffix))
                .slice(0, 5)
                .map((s) => {
                  const baseSymbol = s.replace(MARKETS[market].suffix, '');
                  if (POPULAR_STOCKS[market]?.includes(baseSymbol)) return null;
                  return (
                    <span
                      key={s}
                      className={`indicator-tag ${getFullSymbol() === s ? 'indicator-tag--active' : ''}`}
                      onClick={() => setSymbol(baseSymbol)}
                    >
                      {baseSymbol}
                    </span>
                  );
                })}
            </div>
          </div>
        )}

        {/* Stats Panel */}
        {summary && <StatsPanel summary={summary} priceChange={priceChange} />}

        {/* Chart Container */}
        <div className="chart-container">
          <div className="chart-header">
            <div className="chart-header__title">
              <span className="chart-header__symbol">{getFullSymbol()}</span>
              <span className="chart-header__market">{MARKETS[market]?.name}</span>
            </div>
            {summary && priceChange && (
              <div className="chart-header__price">
                <span className="chart-header__current-price">
                  {formatNumber(summary.last_close)}
                </span>
                <span className={`chart-header__change ${priceChange.isUp ? 'chart-header__change--up' : 'chart-header__change--down'}`}>
                  {priceChange.isUp ? '+' : ''}{formatNumber(priceChange.change)} ({priceChange.changePercent.toFixed(2)}%)
                </span>
              </div>
            )}
          </div>
          <div className="chart-wrapper">
            {loading ? (
              <div className="loading">
                <div className="loading__spinner" />
                <p>Loading chart data...</p>
              </div>
            ) : error ? (
              <div className="error">
                <div className="error__icon">⚠️</div>
                <p>{error}</p>
                <button className="btn btn--secondary" onClick={handleLoadChart}>
                  Try Again
                </button>
              </div>
            ) : (
              <CandlestickChart data={candleData} volumeData={volumeData} symbol={getFullSymbol()} />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}

export default App;
