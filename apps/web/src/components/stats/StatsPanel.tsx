import React from 'react';
import type { StockSummary, PriceChange } from '../../types';

interface StatsPanelProps {
  summary: StockSummary;
  priceChange: PriceChange | null;
}

function formatNumber(num: number | null | undefined): string {
  if (num === null || num === undefined) return '-';
  return new Intl.NumberFormat('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

function formatVolume(num: number | null | undefined): string {
  if (num === null || num === undefined) return '-';
  if (num >= 1e9) return (num / 1e9).toFixed(2) + 'B';
  if (num >= 1e6) return (num / 1e6).toFixed(2) + 'M';
  if (num >= 1e3) return (num / 1e3).toFixed(2) + 'K';
  return num.toString();
}

export const StatsPanel: React.FC<StatsPanelProps> = ({ summary, priceChange }) => {
  return (
    <div className="stats-panel">
      <div className="stat-card">
        <div className="stat-card__label">Last Price</div>
        <div className={`stat-card__value ${priceChange?.isUp ? 'stat-card__value--up' : 'stat-card__value--down'}`}>
          {formatNumber(summary.last_close)}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-card__label">Change</div>
        <div className={`stat-card__value ${priceChange?.isUp ? 'stat-card__value--up' : 'stat-card__value--down'}`}>
          {priceChange?.isUp ? '▲' : '▼'} {formatNumber(Math.abs(priceChange?.change || 0))} 
          ({priceChange?.changePercent?.toFixed(2)}%)
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-card__label">Volume</div>
        <div className="stat-card__value">{formatVolume(summary.last_volume)}</div>
      </div>
      <div className="stat-card">
        <div className="stat-card__label">RSI (14)</div>
        <div className="stat-card__value" style={{
          color: summary.last_rsi && summary.last_rsi > 70 ? '#ef5350' :
                 summary.last_rsi && summary.last_rsi < 30 ? '#26a69a' : '#d1d4dc'
        }}>
          {summary.last_rsi?.toFixed(2) || '-'}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-card__label">MACD</div>
        <div className={`stat-card__value ${summary.last_macd && summary.last_macd >= 0 ? 'stat-card__value--up' : 'stat-card__value--down'}`}>
          {summary.last_macd?.toFixed(4) || '-'}
        </div>
      </div>
      <div className="stat-card">
        <div className="stat-card__label">Total Records</div>
        <div className="stat-card__value">{summary.total_records?.toLocaleString()}</div>
      </div>
    </div>
  );
};
