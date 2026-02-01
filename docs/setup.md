# Developer Setup Guide

## Prerequisites

- **Node.js** 18+ (for API and Web)
- **Python** 3.10+ (for Data Pipeline)
- **ClickHouse** (local or Docker)

## Quick Setup

### 1. Clone and Enter Project

```bash
cd TradeLens
```

### 2. Start ClickHouse (Docker)

```bash
docker-compose up -d clickhouse
```

### 3. Install API Dependencies

```bash
cd apps/api
cp .env.example .env
npm install
```

### 4. Install Web Dependencies

```bash
cd apps/web
npm install
```

### 5. Install Python Pipeline

```bash
cd pipeline
pip install -e .
```

### 6. Create Database Table

```bash
tradelens create-table
```

### 7. Start Development Servers

Terminal 1 (API):
```bash
cd apps/api
npm run dev
```

Terminal 2 (Web):
```bash
cd apps/web
npm run dev
```

## Fetching Data

```bash
tradelens fetch -s AAPL -m US -d 1week
```

## Accessing the Dashboard

Open http://localhost:3000

## Environment Variables

Copy `.env.example` to `.env` and configure:

| Variable | Description | Default |
|----------|-------------|---------|
| `CLICKHOUSE_HOST` | ClickHouse server URL | `http://localhost:8123` |
| `CLICKHOUSE_USER` | Database username | `default` |
| `CLICKHOUSE_PASSWORD` | Database password | (empty) |
| `CLICKHOUSE_DB` | Database name | `default` |
