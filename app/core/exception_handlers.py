from fastapi import Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from asyncpg.exceptions import ForeignKeyViolationError

def register_exception_handlers(app):
    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        if isinstance(exc.orig, ForeignKeyViolationError):
            return JSONResponse(
                status_code=400,
                content={"detail": "Invalid foreign key reference"},
            )

        return JSONResponse(
            status_code=500,
            content={"detail": "Database integrity error"},
        )
