"""Custom exception handlers registered on the app in create_app()."""
from fastapi import Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


async def validation_error_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Same 422 {"detail": [...]} shape as FastAPI's default, minus each error's "input".

    The default handler echoes the rejected value back, which for a password
    means sending it into logs, proxies and error monitoring. Clients only need
    "loc" and "msg" to show the error next to the right field.
    """
    errors = [
        {key: value for key, value in error.items() if key != "input"} for error in exc.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail": jsonable_encoder(errors)},
    )
