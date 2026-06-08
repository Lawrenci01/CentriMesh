"""initial database

Revision ID: 20260608_0001
Revises:
Create Date: 2026-06-08 00:01:00.000000
"""
from alembic import op
import geoalchemy2
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20260608_0001"
down_revision = None
branch_labels = None
depends_on = None

user_role = postgresql.ENUM("citizen", "responder", "admin", name="user_role")
alert_severity = postgresql.ENUM("low", "medium", "high", "critical", name="alert_severity")
hazard_type = postgresql.ENUM(
    "flood",
    "landslide",
    "typhoon",
    "medical",
    "distress",
    "infrastructure",
    name="hazard_type",
)
rescue_status = postgresql.ENUM(
    "pending",
    "acknowledged",
    "inProgress",
    "resolved",
    "cancelled",
    name="rescue_status",
)
family_member_status = postgresql.ENUM("safe", "waiting", "needsHelp", name="family_member_status")
sensor_node_status = postgresql.ENUM("online", "offline", "degraded", name="sensor_node_status")


def upgrade() -> None:
    bind = op.get_bind()
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    user_role.create(bind, checkfirst=True)
    alert_severity.create(bind, checkfirst=True)
    hazard_type.create(bind, checkfirst=True)
    rescue_status.create(bind, checkfirst=True)
    family_member_status.create(bind, checkfirst=True)
    sensor_node_status.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("role", postgresql.ENUM(name="user_role", create_type=False), nullable=False),
        sa.Column("region", sa.String(length=120), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=True)

    op.create_table(
        "alerts",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("title", sa.String(length=160), nullable=False),
        sa.Column("location", sa.String(length=255), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("severity", postgresql.ENUM(name="alert_severity", create_type=False), nullable=False),
        sa.Column("hazard_type", postgresql.ENUM(name="hazard_type", create_type=False), nullable=False),
        sa.Column("area", geoalchemy2.Geometry(geometry_type="POLYGON", srid=4326, spatial_index=True), nullable=True),
        sa.Column("issued_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "sensor_nodes",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("hardware_id", sa.String(length=120), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("barangay", sa.String(length=160), nullable=True),
        sa.Column("location", geoalchemy2.Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False),
        sa.Column("battery_percent", sa.Integer(), nullable=False),
        sa.Column("status", postgresql.ENUM(name="sensor_node_status", create_type=False), nullable=False),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_sensor_nodes_hardware_id"), "sensor_nodes", ["hardware_id"], unique=True)

    op.create_table(
        "evacuation_centers",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("address", sa.String(length=255), nullable=True),
        sa.Column("capacity", sa.Integer(), nullable=True),
        sa.Column("current_occupancy", sa.Integer(), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("location", geoalchemy2.Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "safe_routes",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("label", sa.String(length=160), nullable=False),
        sa.Column("origin_label", sa.String(length=255), nullable=True),
        sa.Column("destination_label", sa.String(length=255), nullable=True),
        sa.Column("distance_km", sa.Float(), nullable=False),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False),
        sa.Column("risk_level", sa.String(length=40), nullable=False),
        sa.Column("path", geoalchemy2.Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "blocked_roads",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("label", sa.String(length=160), nullable=False),
        sa.Column("reason", sa.String(length=255), nullable=False),
        sa.Column("risk_level", sa.String(length=40), nullable=False),
        sa.Column("segment", geoalchemy2.Geometry(geometry_type="LINESTRING", srid=4326, spatial_index=True), nullable=False),
        sa.Column("reported_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "community_reports",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("source_channel", sa.String(length=40), nullable=False),
        sa.Column("hazard_type", postgresql.ENUM(name="hazard_type", create_type=False), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("validated", sa.Boolean(), nullable=False),
        sa.Column("location_label", sa.String(length=255), nullable=True),
        sa.Column("location", geoalchemy2.Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "family_members",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("relationship", sa.String(length=80), nullable=False),
        sa.Column("status", postgresql.ENUM(name="family_member_status", create_type=False), nullable=False),
        sa.Column("avatar_url", sa.String(length=500), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_family_members_user_id"), "family_members", ["user_id"], unique=False)

    op.create_table(
        "rescue_requests",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=True),
        sa.Column("emergency_type", postgresql.ENUM(name="hazard_type", create_type=False), nullable=False),
        sa.Column("people_needing_help", sa.Integer(), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("status", postgresql.ENUM(name="rescue_status", create_type=False), nullable=False),
        sa.Column("location_label", sa.String(length=255), nullable=True),
        sa.Column("location", geoalchemy2.Geometry(geometry_type="POINT", srid=4326, spatial_index=True), nullable=True),
        sa.Column("photo_url", sa.String(length=500), nullable=True),
        sa.Column("priority_score", sa.Integer(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_table(
        "sensor_readings",
        sa.Column("id", sa.UUID(), nullable=False),
        sa.Column("node_id", sa.UUID(), nullable=False),
        sa.Column("water_level_meters", sa.Float(), nullable=True),
        sa.Column("rainfall_mm", sa.Float(), nullable=True),
        sa.Column("soil_moisture", sa.Float(), nullable=True),
        sa.Column("ground_movement_mm", sa.Float(), nullable=True),
        sa.Column("temperature_celsius", sa.Float(), nullable=True),
        sa.Column("signal_strength", sa.Float(), nullable=True),
        sa.Column("recorded_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False),
        sa.ForeignKeyConstraint(["node_id"], ["sensor_nodes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_sensor_readings_node_id"), "sensor_readings", ["node_id"], unique=False)
    op.create_index(op.f("ix_sensor_readings_recorded_at"), "sensor_readings", ["recorded_at"], unique=False)


def downgrade() -> None:
    bind = op.get_bind()

    op.drop_index(op.f("ix_sensor_readings_recorded_at"), table_name="sensor_readings")
    op.drop_index(op.f("ix_sensor_readings_node_id"), table_name="sensor_readings")
    op.drop_table("sensor_readings")
    op.drop_table("rescue_requests")
    op.drop_index(op.f("ix_family_members_user_id"), table_name="family_members")
    op.drop_table("family_members")
    op.drop_table("community_reports")
    op.drop_table("blocked_roads")
    op.drop_table("safe_routes")
    op.drop_table("evacuation_centers")
    op.drop_index(op.f("ix_sensor_nodes_hardware_id"), table_name="sensor_nodes")
    op.drop_table("sensor_nodes")
    op.drop_table("alerts")
    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    sensor_node_status.drop(bind, checkfirst=True)
    family_member_status.drop(bind, checkfirst=True)
    rescue_status.drop(bind, checkfirst=True)
    hazard_type.drop(bind, checkfirst=True)
    alert_severity.drop(bind, checkfirst=True)
    user_role.drop(bind, checkfirst=True)
