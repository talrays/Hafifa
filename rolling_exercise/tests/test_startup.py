from sqlalchemy import inspect

from app.core.database import engine
from app.main import app


async def test_lifespan_creates_measurements_and_alerts_tables() -> None:
    async with app.router.lifespan_context(app):
        async with engine.connect() as connection:
            tables = await connection.run_sync(
                lambda sync_connection: set(
                    inspect(sync_connection).get_table_names()
                )
            )

    assert {"measurements", "alerts"}.issubset(tables)
