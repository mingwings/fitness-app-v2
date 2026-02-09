from __future__ import annotations

from sqlalchemy import Column, Integer, Text, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class Steps(Base):
    __tablename__ = "steps"
    __table_args__ = (
        CheckConstraint("step_count > 0"),
        CheckConstraint("source IN ('manual','garmin','fitbit','whoop','apple_watch','samsung_health')"),
        Index("idx_steps_user_date", "user_id", "date"),
        Index("idx_steps_date", "date"),
    )

    step_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    step_count = Column(Integer, nullable=False)
    date = Column(Text, nullable=False)
    source = Column(Text, default="manual")
    notes = Column(Text, nullable=True)
    created_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="steps")
