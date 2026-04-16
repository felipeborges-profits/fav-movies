from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db_session
from app.db.uow import SQLAlchemyUnitOfWork
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate, MovieRead
from app.services.movie_service import MovieService


router = APIRouter(prefix="/movies", tags=["movies"])


def get_movie_service(session: AsyncSession = Depends(get_db_session)) -> MovieService:
    repository = MovieRepository(session)
    uow = SQLAlchemyUnitOfWork(session)
    return MovieService(repository, uow)


@router.get("", response_model=list[MovieRead])
async def list_movies(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    service: MovieService = Depends(get_movie_service),
):
    return await service.list_movies(skip=skip, limit=limit)


@router.get("/{movie_id}", response_model=MovieRead)
async def get_movie(movie_id: int, service: MovieService = Depends(get_movie_service)):
    return await service.get_movie(movie_id)


@router.post("", response_model=MovieRead, status_code=status.HTTP_201_CREATED)
async def create_movie(movie_in: MovieCreate, service: MovieService = Depends(get_movie_service)):
    return await service.create_movie(movie_in)


@router.delete("/{movie_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_movie(movie_id: int, service: MovieService = Depends(get_movie_service)):
    await service.delete_movie(movie_id)
    return None
