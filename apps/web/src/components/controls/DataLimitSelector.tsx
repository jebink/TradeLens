import React from 'react';
import { DATA_LIMIT_OPTIONS } from '../../config/constants';

interface DataLimitSelectorProps {
  limit: number;
  onChange: (limit: number) => void;
}

export const DataLimitSelector: React.FC<DataLimitSelectorProps> = ({ limit, onChange }) => {
  return (
    <div className="control-group">
      <label>Data Points</label>
      <select value={limit} onChange={(e) => onChange(parseInt(e.target.value, 10))}>
        {DATA_LIMIT_OPTIONS.map((opt) => (
          <option key={opt} value={opt}>
            {opt.toLocaleString()}
          </option>
        ))}
      </select>
    </div>
  );
};
