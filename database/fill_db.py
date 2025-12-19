import json

from sqlalchemy import create_engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import sessionmaker

from config import settings
from database.models import Videos, VideoSnapshots

url = settings.DB_URL

engin = create_engine(url)
session_maker = sessionmaker(engin)


def fill():
    with open("../videos.json") as file:
        j = json.load(file)
        videos = j.get("videos")
        snapshots = [snapshot for video in videos for snapshot in video["snapshots"]]

    with session_maker() as session:
        for video in videos:
            session.add(Videos(
                id=video["id"],
                video_created_at=video["video_created_at"],
                views_count=video["views_count"],
                likes_count=video["likes_count"],
                reports_count=video["reports_count"],
                comments_count=video["comments_count"],
                creator_id=video["creator_id"],
                created_at=video["created_at"],
                updated_at=video["updated_at"],
            ))

        for snapshot in snapshots:
            session.add(
                VideoSnapshots(**snapshot)
            )
        try:
            session.commit()
        except IntegrityError:
            print("Database already filled!")


if __name__ == '__main__':
    fill()
