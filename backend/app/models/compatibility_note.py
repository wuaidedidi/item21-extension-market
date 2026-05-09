from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class CompatibilityNote(TimestampMixin, Base):
    __tablename__ = "compatibility_notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    extension_id: Mapped[int] = mapped_column(ForeignKey("extensions.id"), nullable=False, index=True)
    platform: Mapped[str] = mapped_column(String(80), nullable=False)
    version_range: Mapped[str] = mapped_column(String(80), nullable=False)
    note: Mapped[str] = mapped_column(Text, nullable=False)

    extension = relationship("Extension", back_populates="compatibility_notes")
