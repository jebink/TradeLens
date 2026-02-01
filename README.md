# TradeLens

> Illuminating the market through data and AI.

A production-grade stock market data pipeline and visualization platform.

## 🏗️ Architecture

```
TradeLens/
├── apps/
│   ├── api/          # Express.js REST API (TypeScript)
│   └── web/          # React Dashboard (TypeScript + Vite)
├── pipeline/         # Python Data Pipeline
├── packages/
│   └── shared/       # Shared TypeScript types/constants
└── docs/             # Documentation
```

## 🚀 Quick Start

### Prerequisites
- Node.js 18+
- Python 3.11+
- ClickHouse (local or Docker)

### 1. Install Dependencies

```bash
# API
cd apps/api && npm install

# Web
cd apps/web && npm install

# Python Pipeline
cd pipeline && pip install -e .
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your ClickHouse credentials
```

### 3. Start Services

```bash
# Terminal 1: API Server
cd apps/api && npm run dev

# Terminal 2: Web Dashboard
cd apps/web && npm run dev
```

### 4. Fetch Stock Data

```bash
# Create table (first time only)
tradelens create-table

# Fetch data
tradelens fetch --symbol AAPL --market US --duration 1week
```

Open http://localhost:3000 to view the dashboard.

## 🐳 Docker

```bash
# Start all services
docker-compose up -d

# Stop
docker-compose down
```

## 📚 Documentation

- [Setup Guide](docs/setup.md)
- [API Reference](docs/api.md)
- [Architecture](docs/architecture.md)

## 📂 Project Structure

| Directory | Description |
|-----------|-------------|
| `apps/api` | Express.js backend serving stock data from ClickHouse |
| `apps/web` | React frontend with TradingView-style candlestick charts |
| `pipeline` | Python scripts for fetching data and calculating indicators |
| `packages/shared` | Shared constants and TypeScript types |

## 🛠️ Tech Stack

- **API**: Express.js, TypeScript, @clickhouse/client
- **Web**: React 18, Vite, TypeScript, lightweight-charts
- **Pipeline**: Python, yfinance, ta, clickhouse-connect
- **Database**: ClickHouse
