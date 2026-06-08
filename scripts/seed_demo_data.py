import asyncio
import uuid
from datetime import UTC, datetime, timedelta

from geoalchemy2.elements import WKTElement
from sqlalchemy import delete

from app.db.session import AsyncSessionLocal
from app.models import (
    Alert,
    BlockedRoad,
    CommunityReport,
    EvacuationCenter,
    FamilyMember,
    RescueRequest,
    SafeRoute,
    SensorNode,
    SensorReading,
    User,
)
from app.models.enums import (
    AlertSeverity,
    FamilyMemberStatus,
    HazardType,
    RescueStatus,
    SensorNodeStatus,
    UserRole,
)


DEMO_USER_ID = uuid.UUID("10000000-0000-0000-0000-000000000001")
DEMO_RESPONDER_ID = uuid.UUID("10000000-0000-0000-0000-000000000002")

ALERT_IDS = [
    uuid.UUID("20000000-0000-0000-0000-000000000001"),
    uuid.UUID("20000000-0000-0000-0000-000000000002"),
    uuid.UUID("20000000-0000-0000-0000-000000000003"),
]
RESCUE_IDS = [
    uuid.UUID("30000000-0000-0000-0000-000000000001"),
    uuid.UUID("30000000-0000-0000-0000-000000000002"),
    uuid.UUID("30000000-0000-0000-0000-000000000003"),
]
NODE_IDS = [
    uuid.UUID("40000000-0000-0000-0000-000000000001"),
    uuid.UUID("40000000-0000-0000-0000-000000000002"),
    uuid.UUID("40000000-0000-0000-0000-000000000003"),
    uuid.UUID("40000000-0000-0000-0000-000000000004"),
]
READING_IDS = [
    uuid.UUID("41000000-0000-0000-0000-000000000001"),
    uuid.UUID("41000000-0000-0000-0000-000000000002"),
    uuid.UUID("41000000-0000-0000-0000-000000000003"),
    uuid.UUID("41000000-0000-0000-0000-000000000004"),
]
FAMILY_IDS = [
    uuid.UUID("50000000-0000-0000-0000-000000000001"),
    uuid.UUID("50000000-0000-0000-0000-000000000002"),
    uuid.UUID("50000000-0000-0000-0000-000000000003"),
]
ROUTE_IDS = [
    uuid.UUID("60000000-0000-0000-0000-000000000001"),
    uuid.UUID("60000000-0000-0000-0000-000000000002"),
]
CENTER_IDS = [
    uuid.UUID("70000000-0000-0000-0000-000000000001"),
    uuid.UUID("70000000-0000-0000-0000-000000000002"),
    uuid.UUID("70000000-0000-0000-0000-000000000003"),
]
BLOCKED_ROAD_IDS = [
    uuid.UUID("80000000-0000-0000-0000-000000000001"),
    uuid.UUID("80000000-0000-0000-0000-000000000002"),
]
REPORT_IDS = [
    uuid.UUID("90000000-0000-0000-0000-000000000001"),
    uuid.UUID("90000000-0000-0000-0000-000000000002"),
    uuid.UUID("90000000-0000-0000-0000-000000000003"),
]


def point(longitude: float, latitude: float) -> WKTElement:
    return WKTElement(f"POINT({longitude} {latitude})", srid=4326)


def line(points: list[tuple[float, float]]) -> WKTElement:
    coordinates = ", ".join(f"{longitude} {latitude}" for longitude, latitude in points)
    return WKTElement(f"LINESTRING({coordinates})", srid=4326)


def polygon(points: list[tuple[float, float]]) -> WKTElement:
    coordinates = ", ".join(f"{longitude} {latitude}" for longitude, latitude in points)
    return WKTElement(f"POLYGON(({coordinates}))", srid=4326)


async def clear_demo_data() -> None:
    async with AsyncSessionLocal() as session:
        await session.execute(delete(SensorReading).where(SensorReading.id.in_(READING_IDS)))
        await session.execute(delete(RescueRequest).where(RescueRequest.id.in_(RESCUE_IDS)))
        await session.execute(delete(FamilyMember).where(FamilyMember.id.in_(FAMILY_IDS)))
        await session.execute(delete(CommunityReport).where(CommunityReport.id.in_(REPORT_IDS)))
        await session.execute(delete(BlockedRoad).where(BlockedRoad.id.in_(BLOCKED_ROAD_IDS)))
        await session.execute(delete(SafeRoute).where(SafeRoute.id.in_(ROUTE_IDS)))
        await session.execute(delete(EvacuationCenter).where(EvacuationCenter.id.in_(CENTER_IDS)))
        await session.execute(delete(SensorNode).where(SensorNode.id.in_(NODE_IDS)))
        await session.execute(delete(Alert).where(Alert.id.in_(ALERT_IDS)))
        await session.execute(delete(User).where(User.id.in_([DEMO_USER_ID, DEMO_RESPONDER_ID])))
        await session.commit()


async def seed_demo_data() -> None:
    now = datetime.now(UTC)

    async with AsyncSessionLocal() as session:
        session.add_all(
            [
                User(
                    id=DEMO_USER_ID,
                    email="user123@gmail.com",
                    hashed_password="demo-only-use-auth-service-later",
                    full_name="Sentry User",
                    role=UserRole.citizen,
                    region="Naga City, Camarines Sur",
                ),
                User(
                    id=DEMO_RESPONDER_ID,
                    email="responder123@gmail.com",
                    hashed_password="demo-only-use-auth-service-later",
                    full_name="Sentry Responder",
                    role=UserRole.responder,
                    region="Naga City Command Center",
                ),
            ]
        )

        session.add_all(
            [
                Alert(
                    id=ALERT_IDS[0],
                    title="Flash Flood Warning",
                    location="San Felipe, Naga City",
                    message="Water level is rising near low-lying streets. Evacuate toward higher ground.",
                    severity=AlertSeverity.high,
                    hazard_type=HazardType.flood,
                    area=polygon(
                        [
                            (123.1898, 13.6367),
                            (123.2038, 13.6367),
                            (123.2038, 13.6495),
                            (123.1898, 13.6495),
                            (123.1898, 13.6367),
                        ]
                    ),
                    issued_at=now - timedelta(minutes=18),
                    expires_at=now + timedelta(hours=5),
                ),
                Alert(
                    id=ALERT_IDS[1],
                    title="Landslide Watch",
                    location="Concepcion Pequena",
                    message="Saturated slope sensors detected elevated landslide risk after heavy rainfall.",
                    severity=AlertSeverity.medium,
                    hazard_type=HazardType.landslide,
                    area=polygon(
                        [
                            (123.1760, 13.6310),
                            (123.1880, 13.6310),
                            (123.1880, 13.6410),
                            (123.1760, 13.6410),
                            (123.1760, 13.6310),
                        ]
                    ),
                    issued_at=now - timedelta(minutes=43),
                    expires_at=now + timedelta(hours=7),
                ),
                Alert(
                    id=ALERT_IDS[2],
                    title="Blocked Road Advisory",
                    location="Cararayan, Naga City",
                    message="Road obstruction reported. Rescue routing should avoid the marked segment.",
                    severity=AlertSeverity.low,
                    hazard_type=HazardType.infrastructure,
                    area=None,
                    issued_at=now - timedelta(hours=2),
                    expires_at=now + timedelta(hours=10),
                ),
            ]
        )

        session.add_all(
            [
                SensorNode(
                    id=NODE_IDS[0],
                    hardware_id="SM-NAGA-SF-001",
                    name="San Felipe River Node",
                    barangay="San Felipe",
                    location=point(123.1955, 13.6428),
                    battery_percent=87,
                    status=SensorNodeStatus.online,
                    last_seen_at=now - timedelta(minutes=3),
                ),
                SensorNode(
                    id=NODE_IDS[1],
                    hardware_id="SM-NAGA-CP-002",
                    name="Concepcion Slope Node",
                    barangay="Concepcion Pequena",
                    location=point(123.1818, 13.6369),
                    battery_percent=72,
                    status=SensorNodeStatus.online,
                    last_seen_at=now - timedelta(minutes=5),
                ),
                SensorNode(
                    id=NODE_IDS[2],
                    hardware_id="SM-NAGA-TB-003",
                    name="Tambo Flood Gauge",
                    barangay="Tambo",
                    location=point(123.2071, 13.6299),
                    battery_percent=64,
                    status=SensorNodeStatus.degraded,
                    last_seen_at=now - timedelta(minutes=21),
                ),
                SensorNode(
                    id=NODE_IDS[3],
                    hardware_id="SM-NAGA-PC-004",
                    name="Pacol Relay Node",
                    barangay="Pacol",
                    location=point(123.1631, 13.6486),
                    battery_percent=93,
                    status=SensorNodeStatus.online,
                    last_seen_at=now - timedelta(minutes=2),
                ),
            ]
        )

        session.add_all(
            [
                SensorReading(
                    id=READING_IDS[0],
                    node_id=NODE_IDS[0],
                    water_level_meters=1.84,
                    rainfall_mm=38.4,
                    soil_moisture=0.78,
                    signal_strength=-82,
                    recorded_at=now - timedelta(minutes=3),
                ),
                SensorReading(
                    id=READING_IDS[1],
                    node_id=NODE_IDS[1],
                    rainfall_mm=42.1,
                    soil_moisture=0.91,
                    ground_movement_mm=4.2,
                    signal_strength=-88,
                    recorded_at=now - timedelta(minutes=5),
                ),
                SensorReading(
                    id=READING_IDS[2],
                    node_id=NODE_IDS[2],
                    water_level_meters=1.28,
                    rainfall_mm=31.7,
                    signal_strength=-101,
                    recorded_at=now - timedelta(minutes=21),
                ),
                SensorReading(
                    id=READING_IDS[3],
                    node_id=NODE_IDS[3],
                    rainfall_mm=29.5,
                    soil_moisture=0.62,
                    temperature_celsius=26.8,
                    signal_strength=-76,
                    recorded_at=now - timedelta(minutes=2),
                ),
            ]
        )

        session.add_all(
            [
                RescueRequest(
                    id=RESCUE_IDS[0],
                    user_id=DEMO_USER_ID,
                    emergency_type=HazardType.distress,
                    people_needing_help=1,
                    description="Resident SOS received. Caller reports rising water near home entrance.",
                    status=RescueStatus.pending,
                    location_label="Naga City, Camarines Sur",
                    location=point(123.1948, 13.6404),
                    priority_score=88,
                    created_at=now - timedelta(minutes=4),
                    updated_at=now - timedelta(minutes=4),
                ),
                RescueRequest(
                    id=RESCUE_IDS[1],
                    emergency_type=HazardType.flood,
                    people_needing_help=12,
                    description="Families stranded near San Felipe low-lying street.",
                    status=RescueStatus.acknowledged,
                    location_label="San Felipe, Naga City",
                    location=point(123.1972, 13.6438),
                    priority_score=94,
                    created_at=now - timedelta(minutes=15),
                    updated_at=now - timedelta(minutes=12),
                ),
                RescueRequest(
                    id=RESCUE_IDS[2],
                    emergency_type=HazardType.landslide,
                    people_needing_help=7,
                    description="Possible slope failure near residential cluster. Access route needs checking.",
                    status=RescueStatus.inProgress,
                    location_label="Concepcion Pequena",
                    location=point(123.1830, 13.6377),
                    priority_score=76,
                    created_at=now - timedelta(minutes=35),
                    updated_at=now - timedelta(minutes=20),
                ),
            ]
        )

        session.add_all(
            [
                FamilyMember(
                    id=FAMILY_IDS[0],
                    user_id=DEMO_USER_ID,
                    name="John Paul Cambiado",
                    relationship="Self",
                    status=FamilyMemberStatus.needsHelp,
                    updated_at=now - timedelta(minutes=4),
                ),
                FamilyMember(
                    id=FAMILY_IDS[1],
                    user_id=DEMO_USER_ID,
                    name="Maria Cambiado",
                    relationship="Mother",
                    status=FamilyMemberStatus.safe,
                    updated_at=now - timedelta(minutes=32),
                ),
                FamilyMember(
                    id=FAMILY_IDS[2],
                    user_id=DEMO_USER_ID,
                    name="Paolo Cambiado",
                    relationship="Brother",
                    status=FamilyMemberStatus.waiting,
                    updated_at=now - timedelta(minutes=18),
                ),
            ]
        )

        session.add_all(
            [
                SafeRoute(
                    id=ROUTE_IDS[0],
                    label="Route to Naga City Science High Evacuation Center",
                    origin_label="San Felipe",
                    destination_label="Naga City Science High School",
                    distance_km=3.8,
                    estimated_minutes=14,
                    risk_level="Low",
                    path=line(
                        [
                            (123.1955, 13.6428),
                            (123.1988, 13.6390),
                            (123.2025, 13.6361),
                            (123.2069, 13.6334),
                        ]
                    ),
                    created_at=now - timedelta(minutes=10),
                ),
                SafeRoute(
                    id=ROUTE_IDS[1],
                    label="Responder Route via Magsaysay Avenue",
                    origin_label="Naga City Command Center",
                    destination_label="Concepcion Pequena",
                    distance_km=4.6,
                    estimated_minutes=18,
                    risk_level="Medium",
                    path=line(
                        [
                            (123.1910, 13.6218),
                            (123.1881, 13.6268),
                            (123.1847, 13.6320),
                            (123.1818, 13.6369),
                        ]
                    ),
                    created_at=now - timedelta(minutes=16),
                ),
            ]
        )

        session.add_all(
            [
                EvacuationCenter(
                    id=CENTER_IDS[0],
                    name="Naga City Science High School",
                    address="Concepcion Grande, Naga City",
                    capacity=420,
                    current_occupancy=136,
                    is_active=True,
                    location=point(123.2069, 13.6334),
                ),
                EvacuationCenter(
                    id=CENTER_IDS[1],
                    name="Jesse M. Robredo Coliseum",
                    address="CBD II, Naga City",
                    capacity=1200,
                    current_occupancy=288,
                    is_active=True,
                    location=point(123.1945, 13.6219),
                ),
                EvacuationCenter(
                    id=CENTER_IDS[2],
                    name="Pacol Elementary School",
                    address="Pacol, Naga City",
                    capacity=300,
                    current_occupancy=58,
                    is_active=True,
                    location=point(123.1615, 13.6487),
                ),
            ]
        )

        session.add_all(
            [
                BlockedRoad(
                    id=BLOCKED_ROAD_IDS[0],
                    label="Cararayan Road Obstruction",
                    reason="Fallen tree and debris",
                    risk_level="Low",
                    segment=line([(123.1782, 13.6510), (123.1835, 13.6480)]),
                    reported_at=now - timedelta(hours=2),
                ),
                BlockedRoad(
                    id=BLOCKED_ROAD_IDS[1],
                    label="Tambo Flooded Segment",
                    reason="Knee-deep floodwater",
                    risk_level="High",
                    segment=line([(123.2056, 13.6305), (123.2110, 13.6288)]),
                    reported_at=now - timedelta(minutes=27),
                ),
            ]
        )

        session.add_all(
            [
                CommunityReport(
                    id=REPORT_IDS[0],
                    message="Tubig po lampas tuhod na sa San Felipe, may matanda na hindi makalabas.",
                    source_channel="sms",
                    hazard_type=HazardType.flood,
                    confidence_score=0.93,
                    validated=True,
                    location_label="San Felipe, Naga City",
                    location=point(123.1966, 13.6432),
                    submitted_at=now - timedelta(minutes=11),
                ),
                CommunityReport(
                    id=REPORT_IDS[1],
                    message="May bitak sa lupa malapit sa bahay sa Concepcion Pequena pagkatapos ng ulan.",
                    source_channel="ussd",
                    hazard_type=HazardType.landslide,
                    confidence_score=0.81,
                    validated=True,
                    location_label="Concepcion Pequena",
                    location=point(123.1825, 13.6371),
                    submitted_at=now - timedelta(minutes=24),
                ),
                CommunityReport(
                    id=REPORT_IDS[2],
                    message="Blocked road near Cararayan, hindi madaanan ng sasakyan.",
                    source_channel="sms",
                    hazard_type=HazardType.infrastructure,
                    confidence_score=0.74,
                    validated=False,
                    location_label="Cararayan, Naga City",
                    location=point(123.1804, 13.6497),
                    submitted_at=now - timedelta(hours=1),
                ),
            ]
        )

        await session.commit()


async def main() -> None:
    await clear_demo_data()
    await seed_demo_data()


if __name__ == "__main__":
    asyncio.run(main())
