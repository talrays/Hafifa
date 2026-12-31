import logging

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.core.exceptions import AppError, CsvFormatError

logger = logging.getLogger(__name__)

STATUS_MAP: dict[type[AppError], int] = {
    CsvFormatError: status.HTTP_400_BAD_REQUEST,
}


def client_error_detail(exc: BaseException, default: str) -> str:
    extra = str(exc).strip()[:500]
    return f"{default} {extra}" if extra else default


async def app_error(request: Request, exc: AppError) -> JSONResponse:
    status_code = STATUS_MAP[type(exc)]
    detail = client_error_detail(exc, exc.message)
    log_fn = logger.error if status_code >= 500 else logger.warning
    log_fn(
        "Handled %s status=%s path=%s detail=%s",
        type(exc).__name__,
        status_code,
        request.url.path,
        detail,
    )
    return JSONResponse(status_code=status_code, content={"detail": detail})


async def not_implemented(
    request: Request, _exc: NotImplementedError
) -> JSONResponse:
    logger.error(
        "Handled NotImplementedError status=%s path=%s",
        status.HTTP_501_NOT_IMPLEMENTED,
        request.url.path,
    )
    return JSONResponse(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        content={"detail": "Not implemented"},
    )


def register_error_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error)
    app.add_exception_handler(NotImplementedError, not_implemented)
