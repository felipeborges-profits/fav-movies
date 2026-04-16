from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.movie import Movie
from app.schemas.movie import MovieCreate


class MovieRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def list_movies(self, skip: int = 0, limit: int = 20) -> list[Movie]:
        result = await self.session.execute(select(Movie).order_by(Movie.id.desc()).offset(skip).limit(limit))
        return list(result.scalars().all())

    async def get_movie(self, movie_id: int) -> Movie | None:
        return await self.session.get(Movie, movie_id)

    async def get_movie_by_identity(self, title: str, director: str, release_year: int) -> Movie | None:
        result = await self.session.execute(
            select(Movie).where(
                func.lower(Movie.title) == title.lower(),
                func.lower(Movie.director) == director.lower(),
                Movie.release_year == release_year,
            )
        )
        return result.scalar_one_or_none()

    async def create_movie(self, movie_in: MovieCreate) -> Movie:
        movie = Movie(**movie_in.model_dump())
        self.session.add(movie)
        await self.session.flush()
        return movie

    async def delete_movie(self, movie: Movie) -> None:
        await self.session.delete(movie)
