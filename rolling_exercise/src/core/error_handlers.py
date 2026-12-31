from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions import CsvFormatError


def client_error_detail(exc: BaseException, default: str) -> str:
    extra = str(exc).strip()[:500]
    return f"{default} {extra}" if extra else default


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CsvFormatError)
    async def csv_format_error(
        _request: Request, exc: CsvFormatError
    ) -> JSONResponse:
        detail = client_error_detail(exc, exc.message)

        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": detail},
        )

    @app.exception_handler(NotImplementedError)
    async def not_implemented(
        _request: Request, _exc: NotImplementedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            content={"detail": "Not implemented"},
        )
