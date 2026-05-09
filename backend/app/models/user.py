from sqlalchemy import Boolean, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.common import TimestampMixin


class User(TimestampMixin, Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str | None] = mapped_column(String(120), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(30), nullable=True)
    bio: Mapped[str | None] = mapped_column(String(280), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="user", nullable=False, index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    created_extensions = relationship("Extension", back_populates="developer", foreign_keys="Extension.developer_id")
    reviews = relationship("ReviewLog", back_populates="reviewer", foreign_keys="ReviewLog.reviewer_id")
    comments = relationship("Comment", back_populates="author", foreign_keys="Comment.user_id")
    installs = relationship("InstallRecord", back_populates="user", foreign_keys="InstallRecord.user_id")
