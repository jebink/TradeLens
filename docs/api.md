# API Reference

Base URL: `http://localhost:5000/api`

## Endpoints

### Health Check

```
GET /api/health
```

**Response:**
```json
{
  "status": "ok",
  "database": "connected",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

---

### Get Markets

```
GET /api/markets
```

**Response:**
```json
{
  "US": { "name": "US (NYSE/NASDAQ)", "suffix": "" },
  "NSE": { "name": "NSE India", "suffix": ".NS" },
  ...
}
```

---

### Get Symbols

```
GET /api/symbols
```

**Response:**
```json
["AAPL", "GOOGL", "MSFT", "RELIANCE.NS"]
```

---

### Get Candlestick Data

```
GET /api/candles/:symbol
```

**Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `symbol` | path | Stock symbol (e.g., `AAPL`, `RELIANCE.NS`) |
| `limit` | query | Max records (default: 1000) |
| `from` | query | Start timestamp |
| `to` | query | End timestamp |

**Response:**
```json
[
  {
    "time": 1705312800,
    "open": 185.50,
    "high": 186.20,
    "low": 185.10,
    "close": 185.90,
    "volume": 1250000
  }
]
```

---

### Get Technical Indicators

```
GET /api/indicators/:symbol
```

**Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| `symbol` | path | Stock symbol |
| `indicators` | query | Comma-separated list (default: `rsi_14,macd,bb_upper,bb_lower`) |
| `limit` | query | Max records |

**Available Indicators:**
- Moving Averages: `sma_5`, `sma_10`, `sma_20`, `sma_50`, `ema_12`, `ema_26`
- Oscillators: `rsi_14`, `macd`, `macd_signal`, `stoch_k`, `stoch_d`
- Bands: `bb_upper`, `bb_middle`, `bb_lower`
- Volume: `obv`, `vwap`
- Other: `atr_14`, `adx`

---

### Get Stock Summary

```
GET /api/summary/:symbol
```

**Response:**
```json
{
  "symbol": "AAPL",
  "last_update": "2024-01-15T10:30:00.000Z",
  "total_records": 2500,
  "last_close": 185.90,
  "last_rsi": 55.23,
  "last_macd": 0.0045
}
```

---

### Get Full Stock Data

```
GET /api/stock/:symbol
```

Returns all columns including all technical indicators.
