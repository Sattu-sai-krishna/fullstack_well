from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func
from .database import Base


class Submission(Base):
    """One user-submitted wellness data point plus the ML model's output."""

    __tablename__ = "submissions"

    id = Column(Integer, primary_key=True, index=True)
    user_name = Column(String, index=True, default="anonymous")

    # Raw input features
    hours_worked = Column(Float, nullable=False)
    sleep_hours = Column(Float, nullable=False)
    stress_level = Column(Float, nullable=False)      # 1-10
    exercise_freq = Column(Float, nullable=False)      # sessions per week
    tasks_completed = Column(Float, nullable=False)    # per day

    # ML model outputs
    burnout_risk_score = Column(Float, nullable=False)   # 0-100
    cluster_label = Column(String, nullable=False)       # human-readable profile
    cluster_id = Column(Integer, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
