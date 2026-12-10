"""FastAPI application factory and global error handlers."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import APP_TITLE, APP_VERSION, DATA_PATH
from app.exceptions import DataSourceError, InvalidFilterError
from app.repository import JobRepository, JsonJobRepository
from app.routers.jobs import router as jobs_router

logger = logging.getLogger(__name__)


def create_app(repo: JobRepository | None = None) -> FastAPI:
    application = FastAPI(title=APP_TITLE, version=APP_VERSION)
    application.state.repo = repo or JsonJobRepository(DATA_PATH)

    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["GET"],
        allow_headers=["*"],
    )

    @application.exception_handler(InvalidFilterError)
    async def handle_invalid_filter(_request: Request, exc: InvalidFilterError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    @application.exception_handler(RequestValidationError)
    async def handle_validation_error(_request: Request, exc: RequestValidationError):
        fields = [
            ".".join(str(part) for part in err.get("loc", []) if part != "query")
            for err in exc.errors()
        ]
        field_list = ", ".join(f for f in fields if f) or "request"
        return JSONResponse(
            status_code=422,
            content={"detail": f"Invalid value for {field_list}."},
        )

    @application.exception_handler(DataSourceError)
    async def handle_data_source_error(_request: Request, _exc: DataSourceError):
        return JSONResponse(
            status_code=503,
            content={"detail": "Job data source is currently unavailable."},
        )

    @application.exception_handler(Exception)
    async def handle_unexpected_error(_request: Request, exc: Exception):
        logger.exception("Unhandled error while processing request: %s", type(exc).__name__)
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected error occurred."},
        )

    @application.get("/health", tags=["health"])
    def health():
        return {"status": "ok"}

    application.include_router(jobs_router)
    return application


app = create_app()
