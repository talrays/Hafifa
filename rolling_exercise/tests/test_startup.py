import asyncio

from sqlalchemy import inspect

from app.core.database import engine
from app.main import app


def test_lifespan_creates_measurements_and_alerts_tables() -> None:
    async def run() -> set[str]:
        async with app.router.lifespan_context(app):
            return set(inspect(engine).get_table_names())

    tables = asyncio.run(run())
    assert {"measurements", "alerts"}.issubset(tables)