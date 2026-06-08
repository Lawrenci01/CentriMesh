from enum import Enum


class UserRole(str, Enum):
    citizen = "citizen"
    responder = "responder"
    admin = "admin"


class AlertSeverity(str, Enum):
    low = "low"
    medium = "medium"
    high = "high"
    critical = "critical"


class HazardType(str, Enum):
    flood = "flood"
    landslide = "landslide"
    typhoon = "typhoon"
    medical = "medical"
    distress = "distress"
    infrastructure = "infrastructure"


class RescueStatus(str, Enum):
    pending = "pending"
    acknowledged = "acknowledged"
    inProgress = "inProgress"
    resolved = "resolved"
    cancelled = "cancelled"


class FamilyMemberStatus(str, Enum):
    safe = "safe"
    waiting = "waiting"
    needsHelp = "needsHelp"


class SensorNodeStatus(str, Enum):
    online = "online"
    offline = "offline"
    degraded = "degraded"
