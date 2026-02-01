import React from 'react';

interface HeaderProps {
  apiStatus: 'checking' | 'connected' | 'disconnected';
}

export const Header: React.FC<HeaderProps> = ({ apiStatus }) => {
  const statusColor =
    apiStatus === 'connected'
      ? '#26a69a'
      : apiStatus === 'disconnected'
      ? '#ef5350'
      : '#ff9800';

  const statusText =
    apiStatus === 'connected'
      ? 'Connected to ClickHouse'
      : apiStatus === 'disconnected'
      ? 'API Disconnected'
      : 'Checking...';

  return (
    <header className="header">
      <div className="header__logo">
        <div className="header__logo-icon">📈</div>
        <span className="header__logo-text">TradeLens</span>
      </div>
      <div className="header__status">
        <span className="header__status-dot" style={{ background: statusColor }} />
        <span>{statusText}</span>
      </div>
    </header>
  );
};
