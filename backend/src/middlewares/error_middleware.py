import logging

from fastapi import Request
from fastapi.responses import JSONResponse

from src.utils.errors import AppError


async def app_error_handler(request: Request, exc: AppError):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.__class__.__name__, "message": exc.message},
    )


async def unhandled_error_handler(request: Request, exc: Exception):
    """Cualquier 500 sale como JSON (antes era texto plano "Internal Server Error" y el cliente fallaba al parsear)."""
    logging.getLogger("uvicorn.error").error("Error no controlado en %s %s", request.method, request.url.path, exc_info=exc)
    return JSONResponse(status_code=500, content={"error": "InternalError", "message": "Error interno del servidor"})
