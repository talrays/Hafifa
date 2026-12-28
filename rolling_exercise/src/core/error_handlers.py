from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(NotImplementedError)
    async def not_implemented(
        _request: Request, _exc: NotImplementedError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=status.HTTP_501_NOT_IMPLEMENTED,
            content={"detail": "Not implemented"},
        )
