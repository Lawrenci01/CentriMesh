from sqlalchemy import case, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Alert, RescueRequest, SensorNode
from app.models.enums import AlertSeverity, RescueStatus, SensorNodeStatus
from app.schemas.dashboard import DashboardStats


async def get_dashboard_stats(db: AsyncSession) -> DashboardStats:
    active_alerts = await db.scalar(select(func.count()).select_from(Alert))
    pending_rescues = await db.scalar(
        select(func.count())
        .select_from(RescueRequest)
        .where(RescueRequest.status.in_([RescueStatus.pending, RescueStatus.acknowledged]))
    )
    online_nodes = await db.scalar(
        select(func.count())
        .select_from(SensorNode)
        .where(SensorNode.status == SensorNodeStatus.online)
    )
    total_nodes = await db.scalar(select(func.count()).select_from(SensorNode))
    highest_severity = await db.scalar(
        select(Alert.severity)
        .order_by(
            case(
                (Alert.severity == AlertSeverity.critical, 4),
                (Alert.severity == AlertSeverity.high, 3),
                (Alert.severity == AlertSeverity.medium, 2),
                else_=1,
            ).desc(),
            Alert.issued_at.desc(),
        )
        .limit(1)
    )

    return DashboardStats(
        active_alerts=active_alerts or 0,
        pending_rescues=pending_rescues or 0,
        online_nodes=online_nodes or 0,
        total_nodes=total_nodes or 0,
        recent_hazard_level=_hazard_level(highest_severity),
    )


def _hazard_level(severity: AlertSeverity | None) -> str:
    if severity is None:
        return "unknown"
    if severity in {AlertSeverity.high, AlertSeverity.critical}:
        return severity.value
    return "moderate" if severity == AlertSeverity.medium else "low"
