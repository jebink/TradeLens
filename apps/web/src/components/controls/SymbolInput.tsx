import React from 'react';

interface SymbolInputProps {
  symbol: string;
  onChange: (symbol: string) => void;
}

export const SymbolInput: React.FC<SymbolInputProps> = ({ symbol, onChange }) => {
  return (
    <div className="control-group">
      <label>Symbol</label>
      <input
        type="text"
        value={symbol}
        onChange={(e) => onChange(e.target.value.toUpperCase())}
        placeholder="Enter symbol..."
      />
    </div>
  );
};
