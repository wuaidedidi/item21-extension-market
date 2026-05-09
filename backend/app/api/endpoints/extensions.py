from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.core.deps import get_current_user, require_roles
from app.core.response import AppError, api_response
from app.db.session import get_db
from app.models import Comment, CompatibilityNote, Extension, ExtensionCategory, InstallRecord, ReviewLog, User, VersionRelease
from app.schemas.extension import (
    CommentCreateRequest,
    CompatibilityNoteCreate,
    ExtensionCreateRequest,
    ExtensionReviewRequest,
    ExtensionUpdateRequest,
    InstallRequest,
    VersionReleaseCreate,
)
from app.services.market import (
    next_version_hint,
    recalc_extension_rating,
    refresh_extension_stats,
    serialize_comment,
    serialize_compatibility_note,
    serialize_extension,
    serialize_install_record,
    serialize_review_log,
    serialize_version,
    upsert_usage_stat,
    utcnow,
)


router = APIRouter(prefix="/extensions", tags=["模块管理"])


def extension_query():
    return select(Extension).options(
        selectinload(Extension.category),
        selectinload(Extension.developer),
        selectinload(Extension.versions),
        selectinload(Extension.compatibility_notes),
        selectinload(Extension.comments).selectinload(Comment.author),
        selectinload(Extension.install_records).selectinload(InstallRecord.user),
    )


@router.get("")
def list_extensions(
    keyword: str | None = None,
    status: str | None = None,
    category_id: int | None = None,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    stmt = extension_query()
    if keyword:
        like = f"%{keyword}%"
        stmt = stmt.where(or_(Extension.name.like(like), Extension.summary.like(like), Extension.slug.like(like)))
    if status:
        stmt = stmt.where(Extension.status == status)
    if category_id:
        stmt = stmt.where(Extension.category_id == category_id)
    total = db.execute(select(func.count()).select_from(stmt.subquery())).scalar_one()
    items = (
        db.execute(stmt.order_by(Extension.created_at.desc()).offset((page - 1) * page_size).limit(page_size))
        .scalars()
        .all()
    )
    return api_response({"items": [serialize_extension(item) for item in items], "total": int(total or 0), "page": page, "page_size": page_size})


@router.get("/install-records")
def list_install_records(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    stmt = select(InstallRecord).options(selectinload(InstallRecord.extension))
    if current_user.role != "admin":
        stmt = stmt.where(InstallRecord.user_id == current_user.id)
    rows = db.execute(stmt.order_by(InstallRecord.created_at.desc())).scalars().all()
    return api_response([serialize_install_record(item) for item in rows])


@router.get("/{extension_id}")
def extension_detail(extension_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.execute(extension_query().where(Extension.id == extension_id)).scalars().first()
    if not item:
        raise AppError("模块不存在")
    result = serialize_extension(item)
    result["versions"] = [serialize_version(v) for v in sorted(item.versions, key=lambda x: x.created_at, reverse=True)]
    result["compatibility_notes"] = [serialize_compatibility_note(v) for v in item.compatibility_notes]
    result["comments"] = [serialize_comment(c) for c in sorted(item.comments, key=lambda x: x.created_at, reverse=True)]
    result["install_records"] = [serialize_install_record(r) for r in item.install_records]
    return api_response(result)


@router.post("", dependencies=[Depends(require_roles("developer", "admin"))])
def create_extension(payload: ExtensionCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    existed = db.execute(select(Extension).where(Extension.slug == payload.slug)).scalar_one_or_none()
    if existed:
        raise AppError("模块标识已存在")
    category = db.get(ExtensionCategory, payload.category_id)
    if not category:
        raise AppError("分类不存在")
    item = Extension(
        name=payload.name,
        slug=payload.slug,
        summary=payload.summary,
        description=payload.description,
        status="draft",
        current_version=payload.current_version,
        category_id=payload.category_id,
        developer_id=current_user.id,
        reviewer_id=None,
    )
    db.add(item)
    db.flush()
    db.add(
        VersionRelease(
            extension_id=item.id,
            version=payload.current_version,
            release_notes="首次提交版本。",
            compatibility="待审核后可安装",
            published_by_id=current_user.id,
            notify_count=0,
            is_latest=True,
        )
    )
    db.commit()
    db.refresh(item)
    return api_response(serialize_extension(item), "模块已提交审核")


@router.put("/{extension_id}", dependencies=[Depends(require_roles("developer", "admin"))])
def update_extension(extension_id: int, payload: ExtensionUpdateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if current_user.role != "admin" and item.developer_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    category = db.get(ExtensionCategory, payload.category_id)
    if not category:
        raise AppError("分类不存在")
    item.name = payload.name
    item.summary = payload.summary
    item.description = payload.description
    item.category_id = payload.category_id
    if item.status == "rejected":
        item.status = "draft"
    db.commit()
    db.refresh(item)
    return api_response(serialize_extension(item), "模块已更新")


@router.post("/{extension_id}/submit", dependencies=[Depends(require_roles("developer", "admin"))])
def submit_extension(extension_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if current_user.role != "admin" and item.developer_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    item.status = "pending"
    item.rejected_reason = None
    db.add(
        ReviewLog(
            extension_id=item.id,
            reviewer_id=current_user.id,
            action="submit",
            message="开发者提交审核",
            status_after="pending",
        )
    )
    db.commit()
    return api_response(None, "已提交审核")


@router.post("/{extension_id}/review", dependencies=[Depends(require_roles("admin", "reviewer"))])
def review_extension(
    extension_id: int, payload: ExtensionReviewRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if payload.action == "approve":
        item.status = "approved"
        item.rejected_reason = None
        item.reviewer_id = current_user.id
        message = payload.message or "审核通过"
    else:
        item.status = "rejected"
        item.reviewer_id = current_user.id
        item.rejected_reason = payload.message or "请完善模块说明后重新提交"
        message = item.rejected_reason
    db.add(
        ReviewLog(
            extension_id=item.id,
            reviewer_id=current_user.id,
            action=payload.action,
            message=payload.message,
            status_after=item.status,
        )
    )
    db.commit()
    return api_response(None, message)


@router.post("/{extension_id}/versions", dependencies=[Depends(require_roles("developer", "admin"))])
def publish_version(
    extension_id: int, payload: VersionReleaseCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if current_user.role != "admin" and item.developer_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    if item.status != "approved":
        raise AppError("模块通过审核后才能发布新版本")
    latest_versions = db.execute(select(VersionRelease).where(VersionRelease.extension_id == extension_id, VersionRelease.is_latest.is_(True))).scalars().all()
    for old in latest_versions:
        old.is_latest = False
    version = VersionRelease(
        extension_id=extension_id,
        version=payload.version,
        release_notes=payload.release_notes,
        compatibility=payload.compatibility,
        published_by_id=current_user.id,
        notify_count=0,
        is_latest=True,
    )
    item.current_version = payload.version
    item.notify_count += 1
    db.add(version)
    db.flush()
    records = db.execute(select(InstallRecord).where(InstallRecord.extension_id == extension_id, InstallRecord.enabled.is_(True))).scalars().all()
    for record in records:
        record.pending_upgrade_version = payload.version
    upsert_usage_stat(db, date.today())
    db.commit()
    return api_response(serialize_version(version), "新版本已发布，已通知安装用户")


@router.post("/{extension_id}/compatibility", dependencies=[Depends(require_roles("developer", "admin"))])
def add_compatibility(
    extension_id: int, payload: CompatibilityNoteCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if current_user.role != "admin" and item.developer_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    note = CompatibilityNote(
        extension_id=extension_id,
        platform=payload.platform,
        version_range=payload.version_range,
        note=payload.note,
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return api_response(serialize_compatibility_note(note), "兼容性说明已保存")


@router.post("/{extension_id}/install")
def install_extension(extension_id: int, payload: InstallRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    if item.status != "approved":
        raise AppError("模块尚未通过审核，暂不能安装")
    record = db.execute(
        select(InstallRecord).where(InstallRecord.extension_id == extension_id, InstallRecord.user_id == current_user.id)
    ).scalar_one_or_none()
    if not record:
        record = InstallRecord(
            extension_id=extension_id,
            user_id=current_user.id,
            installed_version=item.current_version,
            pending_upgrade_version=None,
            environment=payload.environment,
            enabled=True,
            last_activated_at=utcnow(),
            upgraded_at=utcnow(),
        )
        db.add(record)
        item.install_count += 1
        upsert_usage_stat(db, date.today(), install_delta=1)
        message = "安装成功"
    else:
        record.enabled = True
        record.environment = payload.environment
        record.last_activated_at = utcnow()
        message = "已启用"
    if item.current_version != record.installed_version:
        record.pending_upgrade_version = item.current_version
    db.commit()
    db.refresh(record)
    return api_response(serialize_install_record(record), message)


@router.post("/records/{record_id}/toggle")
def toggle_install(record_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.get(InstallRecord, record_id)
    if not record:
        raise AppError("安装记录不存在")
    if current_user.role != "admin" and record.user_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    record.enabled = not record.enabled
    record.last_activated_at = utcnow() if record.enabled else record.last_activated_at
    db.commit()
    return api_response(serialize_install_record(record), "状态已更新")


@router.post("/records/{record_id}/upgrade")
def upgrade_install(record_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    record = db.get(InstallRecord, record_id)
    if not record:
        raise AppError("安装记录不存在")
    if current_user.role != "admin" and record.user_id != current_user.id:
        raise AppError("暂无权限访问该页面")
    item = db.get(Extension, record.extension_id)
    if not item:
        raise AppError("模块不存在")
    if record.installed_version == item.current_version:
        raise AppError("当前已是最新版本")
    record.installed_version = item.current_version
    record.pending_upgrade_version = None
    record.upgraded_at = utcnow()
    record.enabled = True
    item.notify_count = max(item.notify_count - 1, 0)
    upsert_usage_stat(db, date.today(), upgrade_delta=1)
    db.commit()
    db.refresh(record)
    return api_response(serialize_install_record(record), "已升级到最新版本")


@router.post("/{extension_id}/comments")
def add_comment(
    extension_id: int, payload: CommentCreateRequest, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    item = db.get(Extension, extension_id)
    if not item:
        raise AppError("模块不存在")
    install = db.execute(
        select(InstallRecord).where(
            InstallRecord.extension_id == extension_id, InstallRecord.user_id == current_user.id, InstallRecord.enabled.is_(True)
        )
    ).scalar_one_or_none()
    if not install:
        raise AppError("请先安装并启用该模块后再评分")
    comment = Comment(
        extension_id=extension_id,
        user_id=current_user.id,
        rating=payload.rating,
        content=payload.content,
        status="published",
    )
    db.add(comment)
    db.flush()
    recalc_extension_rating(db, item)
    upsert_usage_stat(db, date.today(), comment_delta=1)
    db.commit()
    db.refresh(comment)
    return api_response(serialize_comment(comment), "评论已提交")


@router.get("/{extension_id}/reviews")
def list_reviews(extension_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = db.execute(select(ReviewLog).where(ReviewLog.extension_id == extension_id).order_by(ReviewLog.created_at.desc())).scalars().all()
    return api_response([serialize_review_log(item) for item in rows])


@router.get("/{extension_id}/versions")
def list_versions(extension_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = db.execute(select(VersionRelease).where(VersionRelease.extension_id == extension_id).order_by(VersionRelease.created_at.desc())).scalars().all()
    return api_response([serialize_version(item) for item in rows])


@router.get("/{extension_id}/compatibility")
def list_compatibility(extension_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    rows = db.execute(select(CompatibilityNote).where(CompatibilityNote.extension_id == extension_id).order_by(CompatibilityNote.id.asc())).scalars().all()
    return api_response([serialize_compatibility_note(item) for item in rows])
