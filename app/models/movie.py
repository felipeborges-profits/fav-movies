from datetime import datetime, timezone

from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


TITLE_MAX_LENGTH = 150
DIRECTOR_MAX_LENGTH = 120
MIN_RELEASE_YEAR = 1888
MAX_RELEASE_YEAR = 3000


class Movie(Base):
    __tablename__ = "movies"
    __table_args__ = (
        CheckConstraint(
            f"release_year >= {MIN_RELEASE_YEAR} AND release_year <= {MAX_RELEASE_YEAR}",
            name="ck_movies_release_year_range",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(TITLE_MAX_LENGTH), nullable=False)
    director: Mapped[str] = mapped_column(String(DIRECTOR_MAX_LENGTH), nullable=False)
    release_year: Mapped[int] = mapped_column(Integer, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )

    @staticmethod
    def normalize_text(value: str) -> str:
        # Normalize whitespace to keep identity checks consistent across equivalent inputs.
        return " ".join(value.split())


Index(
    "uq_movies_title_director_release_year_ci",
    func.lower(Movie.title),
    func.lower(Movie.director),
    Movie.release_year,
    unique=True,
)
