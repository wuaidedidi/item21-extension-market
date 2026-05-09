from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class VersionRelease(TimestampMixin, Base):
    __tablename__ = "version_releases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    extension_id: Mapped[int] = mapped_column(ForeignKey("extensions.id"), nullable=False, index=True)
    version: Mapped[str] = mapped_column(String(40), nullable=False)
    release_notes: Mapped[str] = mapped_column(Text, nullable=False)
    compatibility: Mapped[str] = mapped_column(String(255), nullable=False)
    published_by_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    notify_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_latest: Mapped[bool] = mapped_column(default=False, nullable=False)

    extension = relationship("Extension", back_populates="versions")
    published_by = relationship("User")
