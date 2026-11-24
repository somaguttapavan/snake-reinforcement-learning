
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    Float,
    String,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class GameSession(Base):
    __tablename__ = "game_sessions"

    id = Column(Integer, primary_key=True, index=True)
    session_type = Column(String(30), nullable=False)
    model_name = Column(String(150), nullable=True)
    episodes_played = Column(Integer, default=0)
    average_score = Column(Float, nullable=True)
    best_score = Column(Integer, nullable=True)
    worst_score = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    episode_scores = relationship(
        "EpisodeScore",
        back_populates="session",
        cascade="all, delete-orphan"
    )


class EpisodeScore(Base):
    __tablename__ = "episode_scores"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(
        Integer,
        ForeignKey("game_sessions.id"),
        nullable=False
    )
    episode_number = Column(Integer, nullable=False)
    score = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    session = relationship(
        "GameSession",
        back_populates="episode_scores"
    )
