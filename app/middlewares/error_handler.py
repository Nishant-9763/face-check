from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi import status
from fastapi.exception_handlers import RequestValidationError
from fastapi.exceptions import HTTPException

async def http_exception_handler(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"code": exc.status_code, "message": exc.detail},
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={"code": status.HTTP_422_UNPROCESSABLE_ENTITY, "message": str(exc)},
    )
