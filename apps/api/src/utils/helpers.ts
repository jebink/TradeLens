/**
 * Escape string for SQL to prevent injection
 */
export function escapeSQL(str: string): string {
  return str.replace(/'/g, "''");
}

/**
 * Parse limit with default value
 */
export function parseLimit(limit: string | undefined, defaultValue: number = 1000): number {
  const parsed = parseInt(limit || '', 10);
  return isNaN(parsed) ? defaultValue : Math.min(parsed, 10000);
}
