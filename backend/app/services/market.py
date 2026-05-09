from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password, verify_password
from app.models import (
    CompatibilityNote,
    Comment,
    Extension,
    ExtensionCategory,
    InstallRecord,
    ReviewLog,
    UsageStat,
    User,
    VersionRelease,
)


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def serialize_user(user: User) -> dict:
    return {
        "id": user.id,
        "username": user.username,
        "display_name": user.display_name,
        "email": user.email,
        "phone": user.phone,
        "bio": user.bio,
        "role": user.role,
        "is_active": user.is_active,
    }


def serialize_category(category: ExtensionCategory) -> dict:
    return {
        "id": category.id,
        "name": category.name,
        "description": category.description,
        "sort_order": category.sort_order,
    }


def serialize_version(version: VersionRelease) -> dict:
    return {
        "id": version.id,
        "extension_id": version.extension_id,
        "version": version.version,
        "release_notes": version.release_notes,
        "compatibility": version.compatibility,
        "published_by_id": version.published_by_id,
        "notify_count": version.notify_count,
        "is_latest": version.is_latest,
        "created_at": version.created_at,
    }


def serialize_comment(comment: Comment) -> dict:
    return {
        "id": comment.id,
        "extension_id": comment.extension_id,
        "user_id": comment.user_id,
        "rating": comment.rating,
        "content": comment.content,
        "status": comment.status,
        "created_at": comment.created_at,
        "author_name": comment.author.display_name if comment.author else None,
    }


def serialize_install_record(record: InstallRecord) -> dict:
    return {
        "id": record.id,
        "extension_id": record.extension_id,
        "user_id": record.user_id,
        "installed_version": record.installed_version,
        "pending_upgrade_version": record.pending_upgrade_version,
        "environment": record.environment,
        "enabled": record.enabled,
        "last_activated_at": record.last_activated_at,
        "upgraded_at": record.upgraded_at,
        "created_at": record.created_at,
        "extension_name": record.extension.name if record.extension else None,
    }


def serialize_review_log(log: ReviewLog) -> dict:
    return {
        "id": log.id,
        "extension_id": log.extension_id,
        "reviewer_id": log.reviewer_id,
        "action": log.action,
        "message": log.message,
        "status_after": log.status_after,
        "created_at": log.created_at,
        "reviewer_name": log.reviewer.display_name if log.reviewer else None,
    }


def serialize_compatibility_note(note: CompatibilityNote) -> dict:
    return {
        "id": note.id,
        "extension_id": note.extension_id,
        "platform": note.platform,
        "version_range": note.version_range,
        "note": note.note,
    }


def serialize_extension(extension: Extension) -> dict:
    return {
        "id": extension.id,
        "name": extension.name,
        "slug": extension.slug,
        "summary": extension.summary,
        "description": extension.description,
        "status": extension.status,
        "current_version": extension.current_version,
        "category_id": extension.category_id,
        "developer_id": extension.developer_id,
        "reviewer_id": extension.reviewer_id,
        "rejected_reason": extension.rejected_reason,
        "install_count": extension.install_count,
        "avg_rating": float(extension.avg_rating or 0),
        "review_count": extension.review_count,
        "notify_count": extension.notify_count,
        "category_name": extension.category.name if extension.category else None,
        "developer_name": extension.developer.display_name if extension.developer else None,
        "created_at": extension.created_at,
        "updated_at": extension.updated_at,
    }


def recalc_extension_rating(session: Session, extension: Extension) -> None:
    rating_query = select(func.coalesce(func.avg(Comment.rating), 0), func.count(Comment.id)).where(
        Comment.extension_id == extension.id, Comment.status == "published"
    )
    avg_rating, review_count = session.execute(rating_query).one()
    extension.avg_rating = float(avg_rating or 0)
    extension.review_count = int(review_count or 0)


def current_active_user_count(session: Session) -> int:
    query = select(func.count(func.distinct(InstallRecord.user_id))).where(InstallRecord.enabled.is_(True))
    return int(session.execute(query).scalar_one() or 0)


def upsert_usage_stat(session: Session, stat_date: date, install_delta: int = 0, upgrade_delta: int = 0, comment_delta: int = 0) -> None:
    stat = session.execute(select(UsageStat).where(UsageStat.stat_date == stat_date)).scalar_one_or_none()
    if not stat:
        stat = UsageStat(
            stat_date=stat_date,
            metric="daily",
            install_count=0,
            upgrade_count=0,
            active_user_count=0,
            comment_count=0,
        )
        session.add(stat)
        session.flush()
    stat.install_count += install_delta
    stat.upgrade_count += upgrade_delta
    stat.comment_count += comment_delta
    stat.active_user_count = current_active_user_count(session)


def refresh_extension_stats(session: Session, extension: Extension) -> None:
    extension.install_count = int(
        session.execute(select(func.count(InstallRecord.id)).where(InstallRecord.extension_id == extension.id)).scalar_one()
        or 0
    )
    recalc_extension_rating(session, extension)


def ensure_seed_data(session: Session) -> None:
    admin = session.execute(select(User).where(User.username == "admin")).scalar_one_or_none()
    admin_password = hash_password("123456")
    if not admin:
        admin = User(
            username="admin",
            password_hash=admin_password,
            display_name="系统管理员",
            email="admin@example.com",
            phone="13800000000",
            role="admin",
            is_active=True,
        )
        session.add(admin)
        session.flush()
    else:
        admin.password_hash = admin_password
        admin.display_name = "系统管理员"
        admin.role = "admin"
        admin.is_active = True
        admin.email = admin.email or "admin@example.com"

    reviewer = session.execute(select(User).where(User.username == "reviewer")).scalar_one_or_none()
    if not reviewer:
        reviewer = User(
            username="reviewer",
            password_hash=hash_password("123456"),
            display_name="审核员",
            email="reviewer@example.com",
            phone="13800000001",
            role="reviewer",
            is_active=True,
        )
        session.add(reviewer)

    developer = session.execute(select(User).where(User.username == "dev01")).scalar_one_or_none()
    if not developer:
        developer = User(
            username="dev01",
            password_hash=hash_password("123456"),
            display_name="插件开发者",
            email="dev01@example.com",
            phone="13800000002",
            role="developer",
            is_active=True,
        )
        session.add(developer)

    normal_user = session.execute(select(User).where(User.username == "user01")).scalar_one_or_none()
    if not normal_user:
        normal_user = User(
            username="user01",
            password_hash=hash_password("123456"),
            display_name="普通使用者",
            email="user01@example.com",
            phone="13800000003",
            role="user",
            is_active=True,
        )
        session.add(normal_user)

    session.flush()

    categories = [
        ("办公效率", "提升内部协作与日常处理效率"),
        ("审批流转", "面向审核、流转与记录追踪"),
        ("数据看板", "汇聚模块统计与运营洞察"),
        ("系统集成", "连接内部系统与工具能力"),
    ]
    category_map: dict[str, ExtensionCategory] = {}
    for idx, (name, desc) in enumerate(categories, start=1):
        category = session.execute(select(ExtensionCategory).where(ExtensionCategory.name == name)).scalar_one_or_none()
        if not category:
            category = ExtensionCategory(name=name, description=desc, sort_order=idx)
            session.add(category)
            session.flush()
        category_map[name] = category

    ext_specs = [
        {
            "slug": "workflow-boost",
            "name": "流程加速器",
            "summary": "把重复审批和内部流转收敛成标准化模块。",
            "description": "用于企业内部的审批提效场景，支持模块化字段、版本升级和兼容性说明。",
            "category": category_map["审批流转"],
            "status": "approved",
            "developer": developer,
            "reviewer": reviewer,
            "version": "1.2.0",
        },
        {
            "slug": "ops-board",
            "name": "运营看板",
            "summary": "集中查看模块安装、版本和活跃数据。",
            "description": "适合内部运营和管理人员使用的数据概览扩展，带有统计和版本联动能力。",
            "category": category_map["数据看板"],
            "status": "approved",
            "developer": developer,
            "reviewer": reviewer,
            "version": "2.0.1",
        },
        {
            "slug": "theme-kit",
            "name": "主题扩展包",
            "summary": "统一企业内部工具界面的视觉风格。",
            "description": "为不同工具提供主题和布局扩展包，支持兼容说明和安装历史追踪。",
            "category": category_map["系统集成"],
            "status": "pending",
            "developer": developer,
            "reviewer": None,
            "version": "0.9.0",
        },
    ]

    for spec in ext_specs:
        extension = session.execute(select(Extension).where(Extension.slug == spec["slug"])).scalar_one_or_none()
        if not extension:
            extension = Extension(
                name=spec["name"],
                slug=spec["slug"],
                summary=spec["summary"],
                description=spec["description"],
                status=spec["status"],
                current_version=spec["version"],
                category_id=spec["category"].id,
                developer_id=spec["developer"].id,
                reviewer_id=spec["reviewer"].id if spec["reviewer"] else None,
                install_count=0,
                avg_rating=0,
                review_count=0,
                notify_count=0,
            )
            session.add(extension)
            session.flush()

            session.add(
                VersionRelease(
                    extension_id=extension.id,
                    version=spec["version"],
                    release_notes="首个可用版本，包含基础能力与兼容说明。",
                    compatibility="适配 FastAPI + SQLite 企业内网部署",
                    published_by_id=spec["developer"].id,
                    notify_count=0,
                    is_latest=True,
                )
            )
            session.add(
                CompatibilityNote(
                    extension_id=extension.id,
                    platform="Windows / macOS / Linux",
                    version_range=">= 1.0.0",
                    note="适用于桌面管理端与常规浏览器访问场景。",
                )
            )
            if spec["status"] == "approved":
                session.add(
                    ReviewLog(
                        extension_id=extension.id,
                        reviewer_id=reviewer.id,
                        action="approve",
                        message="已完成审核，符合发布要求。",
                        status_after="approved",
                    )
                )

    session.flush()

    user_install = session.execute(
        select(InstallRecord).where(InstallRecord.user_id == normal_user.id)
    ).scalar_one_or_none()
    approved_extension = session.execute(select(Extension).where(Extension.slug == "workflow-boost")).scalar_one()
    if not user_install:
        session.add(
            InstallRecord(
                extension_id=approved_extension.id,
                user_id=normal_user.id,
                installed_version=approved_extension.current_version,
                pending_upgrade_version=None,
                environment="企业内网",
                enabled=True,
                last_activated_at=utcnow(),
                upgraded_at=utcnow(),
            )
        )
        approved_extension.install_count = 1
        session.add(
            Comment(
                extension_id=approved_extension.id,
                user_id=normal_user.id,
                rating=5,
                content="模块稳定，适合内部推广。",
                status="published",
            )
        )
        upsert_usage_stat(session, date.today(), install_delta=1, comment_delta=1)

    refresh_extension_stats(session, approved_extension)
    session.execute(select(UsageStat)).all()
    stat = session.execute(select(UsageStat).where(UsageStat.stat_date == date.today())).scalar_one_or_none()
    if not stat:
        stat = UsageStat(stat_date=date.today(), metric="daily", install_count=1, upgrade_count=0, active_user_count=current_active_user_count(session), comment_count=1)
        session.add(stat)
    else:
        stat.active_user_count = current_active_user_count(session)
    session.commit()


def next_version_hint(current_version: str) -> str:
    parts = current_version.split(".")
    try:
        major, minor, patch = [int(x) for x in parts[:3]]
    except Exception:
        return "1.0.0"
    return f"{major}.{minor}.{patch + 1}"
