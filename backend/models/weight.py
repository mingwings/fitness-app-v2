from __future__ import annotations

from sqlalchemy import Column, Integer, Text, Float, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship

from database import Base


class WeightLog(Base):
    __tablename__ = "weight_logs"
    __table_args__ = (
        CheckConstraint("weight_kg > 0"),
        Index("idx_weight_user_date", "user_id", "date"),
    )

    weight_log_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False)
    weight_kg = Column(Float, nullable=False)
    date = Column(Text, nullable=False)
    created_at = Column(Text, server_default="(datetime('now'))")

    user = relationship("User", back_populates="weight_logs")
