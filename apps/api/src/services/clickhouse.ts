import { createClient, ClickHouseClient } from '@clickhouse/client';
import { config } from '../config';

let client: ClickHouseClient | null = null;

export function getClickHouseClient(): ClickHouseClient {
  if (!client) {
    client = createClient({
      url: config.clickhouse.host,
      username: config.clickhouse.username,
      password: config.clickhouse.password,
      database: config.clickhouse.database,
    });
  }
  return client;
}

export async function checkConnection(): Promise<boolean> {
  try {
    const client = getClickHouseClient();
    await client.query({ query: 'SELECT 1' });
    return true;
  } catch (error) {
    return false;
  }
}
