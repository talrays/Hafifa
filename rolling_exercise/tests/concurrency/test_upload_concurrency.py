import asyncio
import time

from httpx import AsyncClient
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from src.models import Measurement
from tests.helpers import air_quality_csv, city_rows


async def test_upload_handles_many_concurrent_files(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    upload_count = 32
    responses = await asyncio.gather(
        *[
            client.post(
                "/upload",
                files={
                    "file": (
                        f"{i}.csv",
                        air_quality_csv(f"2024-11-20,City{i},10,20,2"),
                        "text/csv",
                    )
                },
            )
            for i in range(upload_count)
        ]
    )

    assert all(response.status_code == 200 for response in responses)
    assert all(
        response.json() == {"saved": 1, "skipped": 0, "alerts": 0}
        for response in responses
    )
    assert (
        await db_session.scalar(select(func.count()).select_from(Measurement))
        == upload_count
    )


async def test_upload_handles_concurrent_huge_csvs(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    row_count = 10_000
    first, second = await asyncio.gather(
        client.post(
            "/upload",
            files={
                "file": (
                    "huge-a.csv",
                    air_quality_csv(*city_rows("HugeA", row_count)),
                    "text/csv",
                )
            },
        ),
        client.post(
            "/upload",
            files={
                "file": (
                    "huge-b.csv",
                    air_quality_csv(*city_rows("HugeB", row_count, date="2024-11-21")),
                    "text/csv",
                )
            },
        ),
    )

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json() == {"saved": row_count, "skipped": 0, "alerts": 0}
    assert second.json() == {"saved": row_count, "skipped": 0, "alerts": 0}
    assert (
        await db_session.scalar(select(func.count()).select_from(Measurement))
        == row_count * 2
    )


async def test_upload_small_file_finishes_while_huge_file_is_in_progress(
    client: AsyncClient, db_session: AsyncSession
) -> None:
    row_count = 10_000
    started = time.perf_counter()
    huge_task = asyncio.create_task(
        client.post(
            "/upload",
            files={
                "file": (
                    "huge.csv",
                    air_quality_csv(*city_rows("City", row_count)),
                    "text/csv",
                )
            },
        )
    )
    await asyncio.sleep(0)
    small = await client.post(
        "/upload",
        files={"file": ("small.csv", air_quality_csv("2024-11-21,Haifa,10,20,2"), "text/csv")},
    )
    small_done = time.perf_counter() - started
    huge = await huge_task
    huge_done = time.perf_counter() - started

    assert small.status_code == 200
    assert huge.status_code == 200
    assert small.json() == {"saved": 1, "skipped": 0, "alerts": 0}
    assert huge.json() == {"saved": row_count, "skipped": 0, "alerts": 0}
    assert small_done < huge_done
    assert (
        await db_session.scalar(select(func.count()).select_from(Measurement))
        == row_count + 1
    )
