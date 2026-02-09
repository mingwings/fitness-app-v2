from __future__ import annotations

from sqlalchemy import Column, Integer, Text, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class WearableConnection(Base):
    __tablename__ = "wearable_connections"
    __table_args__ = (
        CheckConstraint("provider IN ('garmin','fitbit','whoop')"),
        CheckConstraint("status IN ('connected','disconnected','error')"),
        Index("idx_wearable_user_provider", "user_id", "provider", unique=True),
    )

    connection_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    provider = Column(Text, nullable=False)
    status = Column(Text, default="disconnected")
    access_token = Column(Text, nullable=True)
    refresh_token = Column(Text, nullable=True)
    token_expires_at = Column(Text, nullable=True)
    last_sync_at = Column(Text, nullable=True)
    last_error = Column(Text, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")
    updated_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="wearable_connections")
