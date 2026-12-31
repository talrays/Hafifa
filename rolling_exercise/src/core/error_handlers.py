from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions import CityNotFound, CsvFormatError


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(CsvFormatError)
    async def csv_format_error(
        _request: Request, exc: CsvFormatError
    ) -> JSONResponse:
        detail = str(exc) or "Uploaded file is not a usable air-quality CSV."
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"detail": detail},
        )

    @app.exception_handler(CityNotFound)
    async def city_not_found(
        _request: Request, exc: CityNotFound
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": str(exc)},
        )

    @app.exception_handler(NotImplementedError)
    async def not_implemented(
        _request: Request, _exc: NotImplementedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            content={"detail": "Not implemented"},
        )
