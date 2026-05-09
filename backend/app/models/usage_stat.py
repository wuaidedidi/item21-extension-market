from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class UsageStat(TimestampMixin, Base):
    __tablename__ = "usage_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    stat_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)
    extension_id: Mapped[int | None] = mapped_column(ForeignKey("extensions.id"), nullable=True, index=True)
    metric: Mapped[str] = mapped_column(String(30), default="daily", nullable=False)
    install_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    upgrade_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    active_user_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    comment_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    extension = relationship("Extension")
