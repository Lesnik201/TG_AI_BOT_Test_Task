from datetime import datetime, date
from sqlalchemy import create_engine, select, func, distinct
from sqlalchemy.orm import sessionmaker

from config import settings
from database.models import Videos, VideoSnapshots


class VideoStats:
    def __init__(self, database_url: str):
        self.engine = create_engine(database_url)
        self.Session = sessionmaker(self.engine)

    def total_videos(self) -> int:
        """Сколько всего видео есть в системе?"""
        stmt = select(func.count(Videos.id))

        with self.Session() as session:
            return session.scalar(stmt) or 0

    def total_videos_by_creator_in_period(self, creator_id: str,
                                          start: datetime, end: datetime) -> int:
        """Сколько видео у креатора вышло в указанный период (включительно)?"""
        # Корректируем end для включения всего дня
        if end.hour == 0 and end.minute == 0 and end.second == 0:
            from datetime import timedelta
            end = end.replace(hour=23, minute=59, second=59, microsecond=999999)

        stmt = select(func.count(Videos.id)).where(
            Videos.creator_id == creator_id,
            Videos.video_created_at.between(start, end)
        )

        with self.Session() as session:
            return session.scalar(stmt) or 0

    def total_videos_with_more_than_views(self, min_views: int = 100_000) -> int:
        """Сколько видео набрало больше указанного количества просмотров?"""
        stmt = select(func.count(Videos.id)).where(
            Videos.views_count > min_views
        )

        with self.Session() as session:
            return session.scalar(stmt) or 0

    def total_views_delta_by_date(self, target_date: datetime):
        """На сколько просмотров в сумме выросли все видео за указанную дату?"""
        start_of_day = target_date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_of_day = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)

        stmt = select(func.sum(VideoSnapshots.delta_views_count)).where(
            VideoSnapshots.created_at.between(start_of_day, end_of_day)
        )

        with self.Session() as session:
            return session.scalar(stmt) or 0

    def count_videos_with_new_views_on_date(self, target_date: datetime) -> int:
        """
        Сколько разных видео получали новые просмотры 27 ноября 2025?
        (подсчет уникальных видео с положительной дельтой просмотров за указанную дату)
        """
        start_date = target_date
        end_date = target_date.replace(hour=23, minute=59, second=59, microsecond=999999)

        stmt = select(func.count(distinct(VideoSnapshots.video_id))).where(
            VideoSnapshots.created_at.between(start_date, end_date),
            VideoSnapshots.delta_views_count > 0
        )

        with self.Session() as session:
            result = session.scalar(stmt)
            return result if result is not None else 0


if __name__ == '__main__':
    url = settings.DB_URL
    stats = VideoStats(url)

    print(f"Сколько всего видео есть в системе? - {stats.total_videos()}")

    print(
        f"Сколько видео у креатора с id aca1061a9d324ecf8c3fa2bb32d7be63 "
        f"вышло с 11 ноября 2025 по 27 ноября 2025 включительно? - "
        f"{stats.total_videos_by_creator_in_period(
            'aca1061a9d324ecf8c3fa2bb32d7be63',
            datetime(2025, 11, 11),
            datetime(2025, 11, 27)  # Будет преобразовано в 23:59:59
        )}"
    )

    print(
        f"Сколько видео набрало больше 100 000 просмотров за всё время? - "
        f"{stats.total_videos_with_more_than_views(100_000)}"
    )

    print(f"На сколько просмотров в сумме выросли все видео 27 ноября 2025? - {stats.total_views_delta_by_date(datetime(2025, 11, 27))}")
    print(
        f"Сколько разных видео получали новые просмотры 27 ноября 2025? - {stats.count_videos_with_new_views_on_date(datetime(2025, 11, 27))}")
