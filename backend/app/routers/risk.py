from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Alert, Fact, PromptSubmission, ProtectedTarget, RiskAssessment
from app.schemas import RiskAssessmentCreate, RiskAssessmentOut
from app.security import require

router = APIRouter(tags=["risk"], dependencies=[Depends(require("service"))])


@router.post("/risk-assessments", response_model=RiskAssessmentOut, status_code=201)
def create_assessment(body: RiskAssessmentCreate, db: Session = Depends(get_db)):
    if db.get(PromptSubmission, body.submission_id) is None:
        raise HTTPException(404, "Submission not found")
    if body.target_id is not None and db.get(ProtectedTarget, body.target_id) is None:
        raise HTTPException(404, "Protected target not found")

    facts = db.scalars(select(Fact).where(Fact.id.in_(body.fact_ids))).all()
    if len(facts) != len(set(body.fact_ids)):
        raise HTTPException(404, "One or more facts not found")

    assessment = RiskAssessment(**body.model_dump(exclude={"fact_ids"}), facts=list(facts))
    db.add(assessment)
    if body.decision != "allow":
        db.add(Alert(assessment=assessment))
    db.commit()
    return assessment
