import { useState, useEffect } from 'react';
import { checkHealth, fetchSymbols } from '../services/api';

type ApiStatus = 'checking' | 'connected' | 'disconnected';

interface UseApiReturn {
  apiStatus: ApiStatus;
  availableSymbols: string[];
}

export function useApi(): UseApiReturn {
  const [apiStatus, setApiStatus] = useState<ApiStatus>('checking');
  const [availableSymbols, setAvailableSymbols] = useState<string[]>([]);

  useEffect(() => {
    async function init() {
      const connected = await checkHealth();
      setApiStatus(connected ? 'connected' : 'disconnected');

      if (connected) {
        try {
          const symbols = await fetchSymbols();
          setAvailableSymbols(symbols);
        } catch {
          console.error('Failed to fetch symbols');
        }
      }
    }
    init();
  }, []);

  return { apiStatus, availableSymbols };
}
