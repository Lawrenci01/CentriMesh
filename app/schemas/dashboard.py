from pydantic import BaseModel


class DashboardStats(BaseModel):
    active_alerts: int
    pending_rescues: int
    online_nodes: int
    total_nodes: int
    recent_hazard_level: str
