import React from 'react';
import { MARKETS } from '../../config/constants';

interface MarketSelectorProps {
  market: string;
  onChange: (market: string) => void;
}

export const MarketSelector: React.FC<MarketSelectorProps> = ({ market, onChange }) => {
  return (
    <div className="control-group">
      <label>Market</label>
      <select value={market} onChange={(e) => onChange(e.target.value)}>
        {Object.entries(MARKETS).map(([key, val]) => (
          <option key={key} value={key}>
            {val.name}
          </option>
        ))}
      </select>
    </div>
  );
};
