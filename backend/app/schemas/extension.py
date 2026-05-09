from datetime import datetime, date

from pydantic import BaseModel, Field

from app.schemas.common import ORMBaseModel


class CompatibilityNoteCreate(BaseModel):
    platform: str = Field(min_length=2, max_length=80)
    version_range: str = Field(min_length=1, max_length=80)
    note: str = Field(min_length=3, max_length=255)


class VersionReleaseCreate(BaseModel):
    version: str = Field(min_length=1, max_length=40)
    release_notes: str = Field(min_length=3, max_length=500)
    compatibility: str = Field(min_length=3, max_length=255)


class ExtensionCreateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    slug: str = Field(min_length=2, max_length=160)
    summary: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=5, max_length=5000)
    category_id: int
    current_version: str = Field(default="0.0.1", max_length=40)


class ExtensionUpdateRequest(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    summary: str = Field(min_length=5, max_length=255)
    description: str = Field(min_length=5, max_length=5000)
    category_id: int


class ExtensionReviewRequest(BaseModel):
    action: str = Field(pattern="^(approve|reject)$")
    message: str | None = Field(default=None, max_length=255)


class InstallRequest(BaseModel):
    environment: str = Field(default="企业内网", max_length=120)


class CommentCreateRequest(BaseModel):
    rating: int = Field(ge=1, le=5)
    content: str = Field(min_length=2, max_length=500)


class ExtensionListFilter(BaseModel):
    keyword: str | None = None
    status: str | None = None
    category_id: int | None = None
    page: int = 1
    page_size: int = 10


class ExtensionSummaryOut(ORMBaseModel):
    id: int
    name: str
    slug: str
    summary: str
    description: str
    status: str
    current_version: str
    category_id: int
    developer_id: int
    reviewer_id: int | None
    rejected_reason: str | None
    install_count: int
    avg_rating: float
    review_count: int
    notify_count: int
    category_name: str | None = None
    developer_name: str | None = None
    created_at: datetime
    updated_at: datetime


class ExtensionDetailOut(ExtensionSummaryOut):
    versions: list[dict] = []
    compatibility_notes: list[dict] = []
    comments: list[dict] = []
    install_records: list[dict] = []


class VersionOut(ORMBaseModel):
    id: int
    extension_id: int
    version: str
    release_notes: str
    compatibility: str
    published_by_id: int
    notify_count: int
    is_latest: bool
    created_at: datetime


class CommentOut(ORMBaseModel):
    id: int
    extension_id: int
    user_id: int
    rating: int
    content: str
    status: str
    created_at: datetime
    author_name: str | None = None


class InstallRecordOut(ORMBaseModel):
    id: int
    extension_id: int
    user_id: int
    installed_version: str
    pending_upgrade_version: str | None
    environment: str
    enabled: bool
    last_activated_at: datetime | None
    upgraded_at: datetime | None
    created_at: datetime
    extension_name: str | None = None


class CompatibilityNoteOut(ORMBaseModel):
    id: int
    extension_id: int
    platform: str
    version_range: str
    note: str


class ReviewLogOut(ORMBaseModel):
    id: int
    extension_id: int
    reviewer_id: int
    action: str
    message: str | None
    status_after: str
    created_at: datetime
    reviewer_name: str | None = None
