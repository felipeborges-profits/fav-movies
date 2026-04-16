from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import MovieConflictError, MovieNotFoundError, MovieValidationError, PersistenceError
from app.db.uow import SQLAlchemyUnitOfWork
from app.models.movie import DIRECTOR_MAX_LENGTH, MAX_RELEASE_YEAR, MIN_RELEASE_YEAR, TITLE_MAX_LENGTH, Movie
from app.repositories.movie_repository import MovieRepository
from app.schemas.movie import MovieCreate


class MovieService:
    def __init__(self, repository: MovieRepository, uow: SQLAlchemyUnitOfWork):
        self.repository = repository
        self.uow = uow

    @staticmethod
    def _validate_movie_input(movie_in: MovieCreate) -> None:
        title = Movie.normalize_text(movie_in.title)
        director = Movie.normalize_text(movie_in.director)

        if not title:
            raise MovieValidationError("Movie title cannot be blank")
        if not director:
            raise MovieValidationError("Movie director cannot be blank")
        if len(title) > TITLE_MAX_LENGTH:
            raise MovieValidationError(f"Movie title exceeds {TITLE_MAX_LENGTH} characters")
        if len(director) > DIRECTOR_MAX_LENGTH:
            raise MovieValidationError(f"Movie director exceeds {DIRECTOR_MAX_LENGTH} characters")
        if movie_in.release_year < MIN_RELEASE_YEAR or movie_in.release_year > MAX_RELEASE_YEAR:
            raise MovieValidationError(
                f"Release year must be between {MIN_RELEASE_YEAR} and {MAX_RELEASE_YEAR}"
            )

    async def list_movies(self, skip: int = 0, limit: int = 20):
        try:
            return await self.repository.list_movies(skip=skip, limit=limit)
        except SQLAlchemyError as exc:
            raise PersistenceError("Failed to list movies") from exc

    async def get_movie(self, movie_id: int):
        try:
            movie = await self.repository.get_movie(movie_id)
            if not movie:
                raise MovieNotFoundError("Movie not found")
            return movie
        except SQLAlchemyError as exc:
            raise PersistenceError("Failed to fetch movie") from exc

    async def create_movie(self, movie_in: MovieCreate):
        self._validate_movie_input(movie_in)
        movie_in = MovieCreate(
            title=Movie.normalize_text(movie_in.title),
            director=Movie.normalize_text(movie_in.director),
            release_year=movie_in.release_year,
        )

        try:
            existing_movie = await self.repository.get_movie_by_identity(
                title=movie_in.title,
                director=movie_in.director,
                release_year=movie_in.release_year,
            )
            if existing_movie:
                raise MovieConflictError("Movie with same title, director and release year already exists")

            movie = await self.repository.create_movie(movie_in)
            await self.uow.commit()
            await self.uow.refresh(movie)
            return movie
        except MovieConflictError:
            await self.uow.rollback()
            raise
        except IntegrityError as exc:
            await self.uow.rollback()
            raise MovieConflictError("Movie with same title, director and release year already exists") from exc
        except SQLAlchemyError as exc:
            await self.uow.rollback()
            raise PersistenceError("Failed to create movie") from exc

    async def delete_movie(self, movie_id: int) -> None:
        try:
            movie = await self.repository.get_movie(movie_id)
            if not movie:
                raise MovieNotFoundError("Movie not found")
            await self.repository.delete_movie(movie)
            await self.uow.commit()
        except MovieNotFoundError:
            await self.uow.rollback()
            raise
        except SQLAlchemyError as exc:
            await self.uow.rollback()
            raise PersistenceError("Failed to delete movie") from exc
