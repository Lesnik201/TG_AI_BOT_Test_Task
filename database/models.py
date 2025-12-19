from datetime import datetime
from typing import List

from sqlalchemy import TIMESTAMP, func, ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    id: Mapped[str] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.now(), server_onupdate=func.now())

    def as_dict(self):
        return {k: v for k, v in self.__dict__.items() if not k.startswith('_')}


class Videos(Base):
    __tablename__ = "videos"

    creator_id: Mapped[str]
    video_created_at: Mapped[datetime]
    views_count: Mapped[int]
    likes_count: Mapped[int]
    comments_count: Mapped[int]
    reports_count: Mapped[int]

    snapshots: Mapped[List["VideoSnapshots"]] = relationship(back_populates="video", cascade='all, delete-orphan')


class VideoSnapshots(Base):
    __tablename__ = "video_snapshots"

    video_id: Mapped[str] = mapped_column(ForeignKey("videos.id"))
    video: Mapped["Videos"] = relationship(back_populates="snapshots")

    views_count: Mapped[int]
    likes_count: Mapped[int]
    comments_count: Mapped[int]
    reports_count: Mapped[int]

    delta_views_count: Mapped[int]
    delta_likes_count: Mapped[int]
    delta_comments_count: Mapped[int]
    delta_reports_count: Mapped[int]
