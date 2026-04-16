from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.exceptions import MovieConflictError, MovieNotFoundError, MovieValidationError, PersistenceError
from app.models.movie import DIRECTOR_MAX_LENGTH, MAX_RELEASE_YEAR, MIN_RELEASE_YEAR, TITLE_MAX_LENGTH
from app.schemas.movie import MovieCreate
from app.services.movie_service import MovieService


@pytest.fixture
def repository_mock() -> Mock:
    repository = Mock()
    repository.list_movies = AsyncMock()
    repository.get_movie = AsyncMock()
    repository.get_movie_by_identity = AsyncMock()
    repository.create_movie = AsyncMock()
    repository.delete_movie = AsyncMock()
    return repository


@pytest.fixture
def uow_mock() -> Mock:
    uow = Mock()
    uow.commit = AsyncMock()
    uow.rollback = AsyncMock()
    uow.refresh = AsyncMock()
    return uow


@pytest.fixture
def service(repository_mock: Mock, uow_mock: Mock) -> MovieService:
    return MovieService(repository=repository_mock, uow=uow_mock)


@pytest.mark.asyncio
async def test_list_movies_success(service: MovieService, repository_mock: Mock) -> None:
    expected_movies = [SimpleNamespace(id=1), SimpleNamespace(id=2)]
    repository_mock.list_movies.return_value = expected_movies

    result = await service.list_movies(skip=10, limit=5)

    assert result == expected_movies
    repository_mock.list_movies.assert_awaited_once_with(skip=10, limit=5)


@pytest.mark.asyncio
async def test_list_movies_raises_persistence_error_on_sqlalchemy_failure(
    service: MovieService, repository_mock: Mock
) -> None:
    repository_mock.list_movies.side_effect = SQLAlchemyError("db is down")

    with pytest.raises(PersistenceError, match="Failed to list movies"):
        await service.list_movies()


@pytest.mark.asyncio
async def test_get_movie_success(service: MovieService, repository_mock: Mock) -> None:
    expected_movie = SimpleNamespace(id=7)
    repository_mock.get_movie.return_value = expected_movie

    result = await service.get_movie(7)

    assert result is expected_movie
    repository_mock.get_movie.assert_awaited_once_with(7)


@pytest.mark.asyncio
async def test_get_movie_raises_not_found_when_movie_does_not_exist(
    service: MovieService, repository_mock: Mock
) -> None:
    repository_mock.get_movie.return_value = None

    with pytest.raises(MovieNotFoundError, match="Movie not found"):
        await service.get_movie(999)


@pytest.mark.asyncio
async def test_create_movie_success_normalizes_and_commits(
    service: MovieService, repository_mock: Mock, uow_mock: Mock
) -> None:
    movie_input = MovieCreate(title="  The   Matrix  ", director="  Lana   Wachowski  ", release_year=1999)
    created_movie = SimpleNamespace(id=1)

    repository_mock.get_movie_by_identity.return_value = None
    repository_mock.create_movie.return_value = created_movie

    result = await service.create_movie(movie_input)

    assert result is created_movie
    repository_mock.get_movie_by_identity.assert_awaited_once_with(
        title="The Matrix",
        director="Lana Wachowski",
        release_year=1999,
    )

    repository_mock.create_movie.assert_awaited_once()
    payload = repository_mock.create_movie.await_args.args[0]
    assert payload.title == "The Matrix"
    assert payload.director == "Lana Wachowski"
    assert payload.release_year == 1999

    uow_mock.commit.assert_awaited_once()
    uow_mock.refresh.assert_awaited_once_with(created_movie)
    uow_mock.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_movie_raises_conflict_when_duplicate_exists(
    service: MovieService, repository_mock: Mock, uow_mock: Mock
) -> None:
    movie_input = MovieCreate(title="Matrix", director="Wachowski", release_year=1999)
    repository_mock.get_movie_by_identity.return_value = SimpleNamespace(id=99)

    with pytest.raises(MovieConflictError, match="already exists"):
        await service.create_movie(movie_input)

    repository_mock.create_movie.assert_not_awaited()
    uow_mock.rollback.assert_awaited_once()
    uow_mock.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_movie_maps_integrity_error_to_conflict(
    service: MovieService, repository_mock: Mock, uow_mock: Mock
) -> None:
    movie_input = MovieCreate(title="Matrix", director="Wachowski", release_year=1999)
    repository_mock.get_movie_by_identity.return_value = None
    repository_mock.create_movie.side_effect = IntegrityError("insert", {}, Exception("duplicate"))

    with pytest.raises(MovieConflictError, match="already exists"):
        await service.create_movie(movie_input)

    uow_mock.rollback.assert_awaited_once()
    uow_mock.commit.assert_not_awaited()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "movie_input,error_match",
    [
        (MovieCreate(title="   ", director="Someone", release_year=1999), "title cannot be blank"),
        (
            MovieCreate(title="A" * (TITLE_MAX_LENGTH + 1), director="Someone", release_year=1999),
            "title exceeds",
        ),
        (
            MovieCreate(title="Valid", director="D" * (DIRECTOR_MAX_LENGTH + 1), release_year=1999),
            "director exceeds",
        ),
        (
            MovieCreate(title="Valid", director="Someone", release_year=MIN_RELEASE_YEAR - 1),
            "Release year must be between",
        ),
        (
            MovieCreate(title="Valid", director="Someone", release_year=MAX_RELEASE_YEAR + 1),
            "Release year must be between",
        ),
    ],
)
async def test_create_movie_validates_domain_rules(
    service: MovieService, repository_mock: Mock, uow_mock: Mock, movie_input: MovieCreate, error_match: str
) -> None:
    with pytest.raises(MovieValidationError, match=error_match):
        await service.create_movie(movie_input)

    repository_mock.get_movie_by_identity.assert_not_awaited()
    repository_mock.create_movie.assert_not_awaited()
    uow_mock.commit.assert_not_awaited()
    uow_mock.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_movie_success(service: MovieService, repository_mock: Mock, uow_mock: Mock) -> None:
    existing_movie = SimpleNamespace(id=1)
    repository_mock.get_movie.return_value = existing_movie

    await service.delete_movie(1)

    repository_mock.delete_movie.assert_awaited_once_with(existing_movie)
    uow_mock.commit.assert_awaited_once()
    uow_mock.rollback.assert_not_awaited()


@pytest.mark.asyncio
async def test_delete_movie_raises_not_found_and_rolls_back(
    service: MovieService, repository_mock: Mock, uow_mock: Mock
) -> None:
    repository_mock.get_movie.return_value = None

    with pytest.raises(MovieNotFoundError, match="Movie not found"):
        await service.delete_movie(404)

    repository_mock.delete_movie.assert_not_awaited()
    uow_mock.commit.assert_not_awaited()
    uow_mock.rollback.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_movie_maps_sqlalchemy_error_to_persistence_error(
    service: MovieService, repository_mock: Mock, uow_mock: Mock
) -> None:
    repository_mock.get_movie.return_value = SimpleNamespace(id=1)
    repository_mock.delete_movie.side_effect = SQLAlchemyError("delete failed")

    with pytest.raises(PersistenceError, match="Failed to delete movie"):
        await service.delete_movie(1)

    uow_mock.commit.assert_not_awaited()
    uow_mock.rollback.assert_awaited_once()
