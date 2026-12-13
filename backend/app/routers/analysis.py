from hashlib import sha256
from fastapi import Header, Query, APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from .. import models, schemas, ml_model
from ..database import get_db

router = APIRouter(prefix="/api", tags=["analysis"])


def owner(x_session: str = Header(pattern=r"^[a-f0-9]{64}$")):
    return "session-" + sha256(x_session.encode()).hexdigest()


@router.post("/compare")
def compare(baseline: schemas.SubmissionCreate, scenario: schemas.SubmissionCreate):
    def evaluate(item):
        if item.hours_worked + item.sleep_hours > 24:
            raise HTTPException(422, "Work and sleep cannot exceed 24 hours.")
        score, group, _, weights = ml_model.predict(item.model_dump())
        return {"score": score, "group": group + 1, "importance": weights}
    a, b = evaluate(baseline), evaluate(scenario)
    return {"baseline": a, "scenario": b, "delta": round(b["score"] - a["score"], 2)}


@router.post("/analyze", response_model=schemas.AnalysisResult)
def analyze_submission(payload: schemas.SubmissionCreate, key: str = Depends(owner), db: Session = Depends(get_db)):
    features = {
        "hours_worked": payload.hours_worked,
        "sleep_hours": payload.sleep_hours,
        "stress_level": payload.stress_level,
        "exercise_freq": payload.exercise_freq,
        "tasks_completed": payload.tasks_completed,
    }

    risk_score, cluster_id, cluster_label, feature_importance = ml_model.predict(features)

    record = models.Submission(
        user_name=key,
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

    message = "Synthetic model output for demonstration only."
    db.expunge(record)
    record.user_name = "anonymous"

    return schemas.AnalysisResult(
        submission=record,
        feature_importance=feature_importance,
        message=message,
    )


@router.get("/history", response_model=List[schemas.SubmissionOut])
def get_history(limit: int = Query(100, ge=1, le=100), key: str = Depends(owner), db: Session = Depends(get_db)):
    query = db.query(models.Submission)
    query = query.filter(models.Submission.user_name == key)
    results = query.order_by(models.Submission.created_at.desc()).limit(limit).all()
    for row in results:
        db.expunge(row)
        row.user_name = "anonymous"
    return list(reversed(results))


@router.get("/summary")
def get_summary(key: str = Depends(owner), db: Session = Depends(get_db)):
    total = db.query(func.count(models.Submission.id)).filter(models.Submission.user_name == key).scalar() or 0
    avg_risk = db.query(func.avg(models.Submission.burnout_risk_score)).filter(models.Submission.user_name == key).scalar()

    cluster_counts = (
        db.query(models.Submission.cluster_label, func.count(models.Submission.id))
        .filter(models.Submission.user_name == key)
        .group_by(models.Submission.cluster_label)
        .all()
    )

    return {
        "total_submissions": total,
        "average_risk_score": round(float(avg_risk), 2) if avg_risk is not None else None,
        "cluster_distribution": {label: count for label, count in cluster_counts},
    }


@router.delete("/submissions/{submission_id}")
def delete_submission(submission_id: int, key: str = Depends(owner), db: Session = Depends(get_db)):
    record = db.query(models.Submission).filter(models.Submission.id == submission_id, models.Submission.user_name == key).first()
    if not record:
        raise HTTPException(status_code=404, detail="Submission not found")
    db.delete(record)
    db.commit()
    return {"deleted": submission_id}
