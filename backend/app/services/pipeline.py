"""Runs one prompt check from start to finish."""
import hashlib
import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Alert, Entity, Fact, PromptSubmission, RiskAssessment, User
from app.schemas import FactIn, PromptCheckRequest, PromptCheckResponse
from app.security import find_secrets
from app.services.engines import assess, extract_facts

WARN_AT, BLOCK_AT = 50, 80  # same thresholds as the frontend's mock


def get_or_create(db: Session, model, **fields):
    row = db.scalar(select(model).filter_by(**fields))
    if row is None:
        row = model(**fields)
        db.add(row)
        db.flush()  # gives the row an id without committing
    return row


def save_facts(db: Session, submission: PromptSubmission, facts: list[FactIn]) -> list[Fact]:
    rows = []
    for fact in facts:
        rows.append(Fact(
            submission=submission,
            subject=get_or_create(db, Entity, **fact.subject.model_dump()),
            predicate=fact.predicate,
            object_entity=get_or_create(db, Entity, **fact.object_entity.model_dump()),
            confidence=fact.confidence,
            sensitivity=fact.sensitivity,
        ))
    db.add_all(rows)
    db.flush()
    return rows


def related_facts(db: Session, new_facts: list[Fact]) -> list[Fact]:
    """Earlier facts about the same subjects, from every user and session."""
    rows = db.scalars(
        select(Fact)
        .join(Fact.submission)
        .where(
            Fact.subject_id.in_({f.subject_id for f in new_facts}),
            PromptSubmission.status != "held",  # held prompts never got out
        )
        .order_by(Fact.id)
    )
    # Keep one copy of each fact, so repeating it does not raise the risk
    return list({(f.subject_id, f.predicate, f.object_id): f for f in rows}.values())


def check_prompt(db: Session, request: PromptCheckRequest) -> PromptCheckResponse:
    leaked = find_secrets(request.masked_prompt)
    if leaked:  # stop here: nothing is stored or sent to the AI
        return PromptCheckResponse(
            decision="block",
            risk_score=100,
            warning=f"Remove the unmasked {', '.join(leaked)} and try again.",
        )

    user = get_or_create(db, User, external_ref=request.employee_id)
    submission = PromptSubmission(
        user=user,
        session_id=request.session_id,
        content_hash=hashlib.sha256(request.masked_prompt.encode()).hexdigest(),
    )
    db.add(submission)
    db.flush()

    new_facts = save_facts(db, submission, extract_facts(request.masked_prompt, str(submission.id)))
    worst, evidence = None, []
    if new_facts:
        evidence = related_facts(db, new_facts)
        new_ids = {f.id for f in new_facts}
        # Only count inferences that this prompt contributes to
        results = [r for r in assess(evidence) if new_ids & set(r["fact_ids"])]
        worst = max(results, key=lambda r: r["score"], default=None)

    score = worst["score"] if worst else 0
    decision = "block" if score >= BLOCK_AT else "warn" if score >= WARN_AT else "allow"
    submission.status = "held" if decision == "block" else "allowed"

    if worst:
        assessment = RiskAssessment(
            submission_id=submission.id,
            score=score,
            decision=decision,
            attacker_inference=worst["inference"],
            is_public=worst["is_public"],
            facts=[f for f in evidence if f.id in worst["fact_ids"]],
        )
        db.add(assessment)
        if decision != "allow":
            db.add(Alert(assessment=assessment))

    db.commit()

    if decision == "allow":
        return PromptCheckResponse(decision=decision, risk_score=score)

    safer = re.sub(r"\[[A-Z]+_\d+\]", "[redacted]", request.masked_prompt)
    return PromptCheckResponse(
        decision=decision,
        risk_score=score,
        warning="Combined with earlier prompts, this could reveal a confidential plan.",
        safer_prompt=safer if safer != request.masked_prompt else "",
    )
