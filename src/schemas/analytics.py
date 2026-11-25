from pydantic import BaseModel


class DayPoint(BaseModel):
    date: str
    created: int
    resolved: int


class CategoryCount(BaseModel):
    name: str
    count: int


class AgentStat(BaseModel):
    id: int
    name: str
    team: str | None = None
    open: int
    resolved: int
    avg_resolution_hours: float | None = None
    avg_rating: float | None = None
    rating_count: int = 0


class AnalyticsOut(BaseModel):
    total: int
    open: int
    resolved: int
    unassigned: int
    created_this_week: int
    created_prev_week: int
    resolved_this_week: int
    avg_resolution_hours: float | None = None
    avg_rating: float | None = None
    rating_count: int
    positive_pct: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
    by_category: list[CategoryCount]
    daily: list[DayPoint]
    agents: list[AgentStat] = []