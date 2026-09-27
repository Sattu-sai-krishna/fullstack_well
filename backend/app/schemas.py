from pydantic import BaseModel, Field
from datetime import datetime


class SubmissionCreate(BaseModel):
    user_name: str = Field(default="anonymous", max_length=50)
    hours_worked: float = Field(..., ge=0, le=24, description="Hours worked per day")
    sleep_hours: float = Field(..., ge=0, le=24, description="Hours slept per day")
    stress_level: float = Field(..., ge=1, le=10, description="Self-rated stress, 1-10")
    exercise_freq: float = Field(..., ge=0, le=14, description="Exercise sessions per week")
    tasks_completed: float = Field(..., ge=0, le=100, description="Tasks completed per day")


class SubmissionOut(BaseModel):
    id: int
    user_name: str
    hours_worked: float
    sleep_hours: float
    stress_level: float
    exercise_freq: float
    tasks_completed: float
    burnout_risk_score: float
    cluster_label: str
    cluster_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AnalysisResult(BaseModel):
    submission: SubmissionOut
    feature_importance: dict
    message: str
