from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from .. import models, schemas, ml_model
from ..database import get_db

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/analyze", response_model=schemas.AnalysisResult)
def analyze_submission(payload: schemas.SubmissionCreate, db: Session = Depends(get_db)):
    features = {
        "hours_worked": payload.hours_worked,
        "sleep_hours": payload.sleep_hours,
        "stress_level": payload.stress_level,
        "exercise_freq": payload.exercise_freq,
        "tasks_completed": payload.tasks_completed,
    }

    risk_score, cluster_id, cluster_label, feature_importance = ml_model.predict(features)

    record = models.Submission(
        user_name=payload.user_name or "anonymous",
        hours_worked=payload.hours_worked,
        sleep_hours=payload.sleep_hours,
        stress_level=payload.stress_level,
        exercise_freq=payload.exercise_freq,
        tasks_completed=payload.tasks_completed,
        burnout_risk_score=risk_score,
        cluster_label=cluster_label,
        cluster_id=cluster_id,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    if risk_score >= 70:
        message = "High burnout risk — consider reducing workload and prioritizing recovery."
    elif risk_score >= 40:
        message = "Moderate risk — small adjustments to sleep or workload could help."
    else:
        message = "Low risk — current habits look sustainable."

    return schemas.AnalysisResult(
        submission=record,
        feature_importance=feature_importance,
        message=message,
    )


@router.get("/history", response_model=List[schemas.SubmissionOut])
def get_history(user_name: str | None = None, limit: int = 100, db: Session = Depends(get_db)):
    query = db.query(models.Submission)
    if user_name:
        query = query.filter(models.Submission.user_name == user_name)
    results = query.order_by(models.Submission.created_at.desc()).limit(limit).all()
    return list(reversed(results))


@router.get("/summary")
def get_summary(db: Session = Depends(get_db)):
    total = db.query(func.count(models.Submission.id)).scalar() or 0
    avg_risk = db.query(func.avg(models.Submission.burnout_risk_score)).scalar()

    cluster_counts = (
        db.query(models.Submission.cluster_label, func.count(models.Submission.id))
        .group_by(models.Submission.cluster_label)
        .all()
    )

    return {
        "total_submissions": total,
        "average_risk_score": round(float(avg_risk), 2) if avg_risk is not None else None,
        "cluster_distribution": {label: count for label, count in cluster_counts},
    }


@router.delete("/submissions/{submission_id}")
def delete_submission(submission_id: int, db: Session = Depends(get_db)):
    record = db.query(models.Submission).filter(models.Submission.id == submission_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Submission not found")
    db.delete(record)
    db.commit()
    return {"deleted": submission_id}
