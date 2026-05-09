from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class Extension(TimestampMixin, Base):
    __tablename__ = "extensions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    slug: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    summary: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="draft", index=True, nullable=False)
    current_version: Mapped[str] = mapped_column(String(40), default="0.0.1", nullable=False)
    category_id: Mapped[int] = mapped_column(ForeignKey("extension_categories.id"), nullable=False)
    developer_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    reviewer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    rejected_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    install_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    avg_rating: Mapped[float] = mapped_column(default=0.0, nullable=False)
    review_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    notify_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    category = relationship("ExtensionCategory", back_populates="extensions")
    developer = relationship("User", back_populates="created_extensions", foreign_keys=[developer_id])
    reviewer = relationship("User", foreign_keys=[reviewer_id])
    versions = relationship("VersionRelease", back_populates="extension", cascade="all, delete-orphan")
    review_logs = relationship("ReviewLog", back_populates="extension", cascade="all, delete-orphan")
    comments = relationship("Comment", back_populates="extension", cascade="all, delete-orphan")
    compatibility_notes = relationship("CompatibilityNote", back_populates="extension", cascade="all, delete-orphan")
    install_records = relationship("InstallRecord", back_populates="extension", cascade="all, delete-orphan")
