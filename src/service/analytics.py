"""The numbers behind the dashboard. Managers see the whole desk, agents see only their own tickets."""

from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from src.repository import analytics as analytics_repo
from src.models.ticket import StatusEnum, PriorityEnum
from src.models.user import RoleEnum
from src.schemas.analytics import AnalyticsOut, DayPoint, CategoryCount, AgentStat
from src.exceptions.exceptions import RepositoryError, ServiceError

IST = timedelta(hours=5, minutes=30)


def _day(moment):
    return (moment + IST).date()


def _hours(start, end) -> float:
    return (end - start).total_seconds() / 3600


def _avg(values, digits=1):
    return round(sum(values) / len(values), digits) if values else None


def get_summary(user, db: Session) -> AnalyticsOut:
    agent_id = user.id if getattr(user.role, "value", user.role) == RoleEnum.AGENT.value else None
    try:
        tickets = analytics_repo.get_tickets(agent_id, db)
        created, resolved = analytics_repo.get_times([t.id for t in tickets], db)
        ratings = analytics_repo.get_ratings(agent_id, db)
        agents = analytics_repo.get_agents(db) if agent_id is None else []
    except RepositoryError as e:
        raise ServiceError("Unable to load the dashboard") from e

    today = _day(datetime.now(timezone.utc).replace(tzinfo=None))
    by_status = {s.value: 0 for s in StatusEnum}
    by_priority = {p.value: 0 for p in PriorityEnum}
    by_category: dict[str, int] = {}
    for t in tickets:
        by_status[t.status.value] += 1
        if t.priority:
            by_priority[t.priority.value] += 1
        by_category[t.category_name or "Uncategorised"] = by_category.get(t.category_name or "Uncategorised", 0) + 1

    resolved_ids = {t.id for t in tickets if t.status == StatusEnum.RESOLVED}
    resolution_hours = [_hours(created[i], resolved[i]) for i in resolved_ids if i in created and i in resolved]

    def count_between(times: dict, first_back: int, last_back: int) -> int:
        """Tickets whose time falls between 'first_back' and 'last_back' days ago (inclusive)."""
        return sum(1 for m in times.values() if last_back <= (today - _day(m)).days <= first_back)

    daily = []
    for back in range(13, -1, -1):
        day = today - timedelta(days=back)
        daily.append(DayPoint(date=day.isoformat(),
                              created=sum(1 for m in created.values() if _day(m) == day),
                              resolved=sum(1 for i, m in resolved.items() if i in resolved_ids and _day(m) == day)))

    stars = [r.stars for r in ratings]
    agent_stats = []
    for aid, name, team in agents:
        mine = [t for t in tickets if t.assigned_to == aid]
        mine_done = {t.id for t in mine if t.status == StatusEnum.RESOLVED}
        agent_stats.append(AgentStat(
            id=aid, name=name, team=team,
            open=len(mine) - len(mine_done), resolved=len(mine_done),
            avg_resolution_hours=_avg([_hours(created[i], resolved[i]) for i in mine_done if i in created and i in resolved]),
            avg_rating=_avg([r.stars for r in ratings if r.assigned_to == aid], 2),
            rating_count=sum(1 for r in ratings if r.assigned_to == aid),
        ))

    return AnalyticsOut(
        total=len(tickets), open=len(tickets) - len(resolved_ids), resolved=len(resolved_ids),
        unassigned=by_status["raised"] if agent_id is None else 0,
        created_this_week=count_between(created, 6, 0), created_prev_week=count_between(created, 13, 7),
        resolved_this_week=count_between({i: m for i, m in resolved.items() if i in resolved_ids}, 6, 0),
        avg_resolution_hours=_avg(resolution_hours),
        avg_rating=_avg(stars, 2), rating_count=len(stars),
        positive_pct=round(100 * sum(1 for s in stars if s >= 4) / len(stars)) if stars else 0,
        by_status=by_status, by_priority=by_priority,
        by_category=[CategoryCount(name=k, count=v) for k, v in sorted(by_category.items(), key=lambda kv: -kv[1])[:6]],
        daily=daily, agents=agent_stats,
    )