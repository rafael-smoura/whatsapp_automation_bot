from sqlalchemy import String, Text, Integer, ForeignKey, UniqueConstraint, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base

class Resource(Base):
    __tablename__ = 'resources'
    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(250))
    category: Mapped[str] = mapped_column(String(50), index=True)
    description: Mapped[str] = mapped_column(Text, default='')
    url: Mapped[str] = mapped_column(String(2048), default='')
    courses: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(25), default='pending', index=True)
    submitted_by: Mapped[str] = mapped_column(String(100))

class Review(Base):
    __tablename__ = 'reviews'
    __table_args__ = (UniqueConstraint('resource_id','user_id'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    resource_id: Mapped[int] = mapped_column(ForeignKey('resources.id'))
    user_id: Mapped[str] = mapped_column(String(100))
    stars: Mapped[int] = mapped_column(Integer)

class Job(Base):
    __tablename__ = 'message_jobs'
    id: Mapped[int] = mapped_column(primary_key=True)
    external_id: Mapped[str] = mapped_column(String(200), unique=True)
    user_id: Mapped[str] = mapped_column(String(100))
    message: Mapped[str] = mapped_column(Text)
    channel: Mapped[str] = mapped_column(String(20), default='demo')
    status: Mapped[str] = mapped_column(String(20), default='queued', index=True)
    reply: Mapped[str] = mapped_column(Text, default='')
    attempts: Mapped[int] = mapped_column(default=0)

class Profile(Base):
    __tablename__ = 'profiles'
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(100), unique=True)
    course: Mapped[str] = mapped_column(String(20), default='')
    semester: Mapped[int] = mapped_column(default=0)
    media: Mapped[str] = mapped_column(String(20), default='unset')
    style: Mapped[str] = mapped_column(String(20), default='auto')
    xp: Mapped[int] = mapped_column(default=0)
    xp_enabled: Mapped[bool] = mapped_column(default=True)
    history: Mapped[list] = mapped_column(JSON, default=list)
    xp_day: Mapped[str] = mapped_column(String(10), default='')
    daily_xp: Mapped[int] = mapped_column(default=0)
    casual_count: Mapped[int] = mapped_column(default=0)
