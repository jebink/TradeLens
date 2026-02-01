# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         TradeLens                              │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   Pipeline   │───▶│  ClickHouse  │◀───│     API      │       │
│  │   (Python)   │    │  (Database)  │    │  (Express)   │       │
│  └──────────────┘    └──────────────┘    └──────┬───────┘       │
│         │                                        │               │
│         │ Fetches data from                      │ REST API      │
│         │ Yahoo Finance                          │               │
│         ▼                                        ▼               │
│  ┌──────────────┐                        ┌──────────────┐       │
│  │   yfinance   │                        │     Web      │       │
│  │   (Yahoo)    │                        │   (React)    │       │
│  └──────────────┘                        └──────────────┘       │
│                                                                  │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Pipeline** fetches OHLCV data from Yahoo Finance
2. **Pipeline** calculates 80+ technical indicators
3. **Pipeline** stores data in **ClickHouse**
4. **API** queries ClickHouse on demand
5. **Web** displays charts using lightweight-charts

## Directory Structure

```
TradeLens/
├── apps/
│   ├── api/                    # Express.js backend
│   │   └── src/
│   │       ├── config/         # Environment config
│   │       ├── routes/         # API endpoints
│   │       ├── services/       # ClickHouse client
│   │       ├── middleware/     # Error handling
│   │       └── utils/          # Helpers
│   │
│   └── web/                    # React frontend
│       └── src/
│           ├── components/     # UI components
│           ├── hooks/          # Custom React hooks
│           ├── services/       # API client
│           └── types/          # TypeScript types
│
├── pipeline/                   # Python data pipeline
│   └── src/tradelens/
│       ├── db/                 # ClickHouse operations
│       ├── fetchers/           # Data sources
│       └── indicators/         # Technical analysis
│
├── packages/
│   └── shared/                 # Shared types/constants
│
└── docs/                       # Documentation
```

## Technology Choices

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Database | ClickHouse | Optimized for time-series, fast aggregations |
| API | Express + TypeScript | Type safety, simple REST API |
| Frontend | React + Vite | Fast builds, modern DX |
| Charts | lightweight-charts | TradingView-quality, small bundle |
| Pipeline | Python | Rich ecosystem for financial analysis |
