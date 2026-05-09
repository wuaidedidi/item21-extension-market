from datetime import date, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.core.response import api_response
from app.db.session import get_db
from app.models import Extension, InstallRecord, UsageStat
from app.models.user import User
from app.services.market import current_active_user_count


router = APIRouter(prefix="/dashboard", tags=["看板"])


@router.get("/metrics")
def metrics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    today = date.today()
    today_stat = db.execute(select(UsageStat).where(UsageStat.stat_date == today)).scalar_one_or_none()
    extension_total = db.execute(select(func.count(Extension.id))).scalar_one()
    pending_review_count = db.execute(select(func.count(Extension.id)).where(Extension.status == "pending")).scalar_one()
    avg_rating = db.execute(select(func.coalesce(func.avg(Extension.avg_rating), 0))).scalar_one()
    pending_upgrade_count = db.execute(
        select(func.count(InstallRecord.id)).where(InstallRecord.pending_upgrade_version.is_not(None), InstallRecord.enabled.is_(True))
    ).scalar_one()
    result = {
        "today_installs": int(today_stat.install_count if today_stat else 0),
        "extension_total": int(extension_total or 0),
        "pending_review_count": int(pending_review_count or 0),
        "avg_rating": float(avg_rating or 0),
        "active_user_count": current_active_user_count(db),
        "pending_upgrade_count": int(pending_upgrade_count or 0),
    }
    return api_response(result)


@router.get("/series")
def series(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    start = date.today() - timedelta(days=6)
    rows = (
        db.execute(select(UsageStat).where(UsageStat.stat_date >= start).order_by(UsageStat.stat_date.asc()))
        .scalars()
        .all()
    )
    return api_response(
        [
            {
                "date": row.stat_date,
                "install_count": row.install_count,
                "upgrade_count": row.upgrade_count,
                "active_user_count": row.active_user_count,
            }
            for row in rows
        ]
    )
