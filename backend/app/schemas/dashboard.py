from datetime import date

from pydantic import BaseModel


class DashboardMetricsOut(BaseModel):
    today_installs: int
    extension_total: int
    pending_review_count: int
    avg_rating: float
    active_user_count: int
    pending_upgrade_count: int


class DailySeriesItem(BaseModel):
    date: date
    install_count: int
    upgrade_count: int
    active_user_count: int
