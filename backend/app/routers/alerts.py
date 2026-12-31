from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert
from app.schemas import AlertOut, Clue
from app.security import require

router = APIRouter(tags=["alerts"], dependencies=[Depends(require("security"))])


@router.get("/api/alerts", response_model=list[AlertOut])  # frontend's path
@router.get("/alerts", response_model=list[AlertOut])      # your spec's path
def list_alerts(limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)):
    alerts = db.scalars(select(Alert).order_by(Alert.id.desc()).limit(limit))
    return [
        AlertOut(
            id=alert.id,
            time=alert.created_at,
            risk_score=alert.assessment.score,
            decision=alert.assessment.decision,
            inferred_secret=alert.assessment.attacker_inference,
            clues=[
                Clue(
                    fact=f"{f.subject.name} {f.predicate} {f.object_entity.name}",
                    employee_id=f.submission.user.external_ref,
                    time=f.created_at,
                )
                for f in alert.assessment.facts
            ],
        )
        for alert in alerts
    ]
