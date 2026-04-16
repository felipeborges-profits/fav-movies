from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.router import api_router
from app.core.exceptions import MovieConflictError, MovieNotFoundError, MovieValidationError, PersistenceError
from app.core.config import settings


app = FastAPI(title=settings.app_name, version=settings.app_version)
app.include_router(api_router)


@app.exception_handler(MovieNotFoundError)
async def handle_movie_not_found(_: Request, exc: MovieNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(MovieConflictError)
async def handle_movie_conflict(_: Request, exc: MovieConflictError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(MovieValidationError)
async def handle_movie_validation(_: Request, exc: MovieValidationError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(PersistenceError)
async def handle_persistence_error(_: Request, __: PersistenceError):
    return JSONResponse(status_code=500, content={"detail": "Internal server error"})


@app.get("/health", tags=["health"])
async def health_check():
    return {"status": "ok"}
