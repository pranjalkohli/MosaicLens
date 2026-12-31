from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Entity, Fact, PromptSubmission
from app.schemas import FactOut, FactsCreate
from app.security import require
from app.services.pipeline import save_facts

router = APIRouter(prefix="/facts", tags=["facts"])


@router.post("", response_model=list[FactOut], status_code=201,
             dependencies=[Depends(require("service"))])
def create_facts(body: FactsCreate, db: Session = Depends(get_db)):
    submission = db.get(PromptSubmission, body.submission_id)
    if submission is None:
        raise HTTPException(404, "Submission not found")
    rows = save_facts(db, submission, body.facts)
    db.commit()
    return rows


@router.get("", response_model=list[FactOut],
            dependencies=[Depends(require("security"))])
def list_facts(
    entity: str | None = None,
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    """Newest first. ?entity= matches either end of a graph edge."""
    query = select(Fact).order_by(Fact.id.desc()).limit(limit)
    if entity:
        ids = select(Entity.id).where(Entity.name == entity.strip().lower())
        query = query.where(or_(Fact.subject_id.in_(ids), Fact.object_id.in_(ids)))
    return db.scalars(query).all()
