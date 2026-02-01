"""ClickHouse client management."""

import clickhouse_connect
from clickhouse_connect.driver import Client

from tradelens.config import ClickHouseConfig


def get_client(config: ClickHouseConfig | None = None) -> Client:
    """Get ClickHouse client instance."""
    if config is None:
        config = ClickHouseConfig.from_env()

    return clickhouse_connect.get_client(
        host=config.host,
        port=config.port,
        username=config.username,
        password=config.password,
        database=config.database,
    )
