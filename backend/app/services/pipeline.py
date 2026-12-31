"""Runs one prompt check from start to finish."""
import hashlib
import re

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from app.models import Alert, Entity, Fact, PromptSubmission, RiskAssessment, User
from app.schemas import FactIn, PromptCheckRequest, PromptCheckResponse
from app.security import find_secrets
from app.services.engines import assess, extract_facts

WARN_AT, BLOCK_AT = 45, 70  # the security engine's HIGH and CRITICAL levels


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


def show(name: str) -> str:
    """Names are stored in lowercase; show masked labels in capitals."""
    return name.upper() if name.startswith("[") else name


def triple(fact: Fact) -> tuple:
    return (fact.subject_id, fact.predicate, fact.object_id)


def related_facts(db: Session, new_facts: list[Fact]) -> list[Fact]:
    """Sent facts within three links of the new ones, plus the new ones."""
    new_ids = {f.id for f in new_facts}
    found = {f.id: f for f in new_facts}
    frontier = list(new_facts)
    for _ in range(3):
        # Months are not followed: sharing a month does not link two projects
        ids = {
            e.id
            for f in frontier
            for e in (f.subject, f.object_entity)
            if e.entity_type != "month"
        }
        rows = db.scalars(
            select(Fact)
            .join(Fact.submission)
            .where(
                or_(Fact.subject_id.in_(ids), Fact.object_id.in_(ids)),
                or_(PromptSubmission.status == "allowed", Fact.id.in_(new_ids)),
            )
        )
        frontier = [f for f in rows if f.id not in found]
        found.update({f.id: f for f in frontier})
    return [found[i] for i in sorted(found)]


def describe(new_facts: list[Fact], earlier: list[Fact]) -> list[str]:
    """Event messages, naming only things that are in this prompt."""
    known = {e.id for f in earlier for e in (f.subject, f.object_entity)}
    known_facts = {triple(f) for f in earlier}
    events = []
    for f in new_facts:
        for e in (f.subject, f.object_entity):
            label = "Connects to earlier information" if e.id in known else "New entity detected"
            events.append(f"{label}: {show(e.name)}")
        if triple(f) not in known_facts:
            events.append(f"New relationship: {show(f.subject.name)} \u2192 {show(f.object_entity.name)}")
    return list(dict.fromkeys(events))


def check_prompt(db: Session, request: PromptCheckRequest) -> PromptCheckResponse:
    leaked = find_secrets(request.masked_prompt)
    if leaked:  # stop here: nothing is stored or sent to the AI
        return PromptCheckResponse(
            decision="block",
            risk_score=100,
            warning=f"Remove the unmasked {', '.join(leaked)} and try again.",
        )

    user = get_or_create(db, User, external_ref=request.employee_id)
    content_hash = hashlib.sha256(request.masked_prompt.encode()).hexdigest()
    already_alerted = db.scalar(
        select(Alert.id)
        .join(Alert.assessment)
        .join(PromptSubmission, PromptSubmission.id == RiskAssessment.submission_id)
        .where(PromptSubmission.user_id == user.id, PromptSubmission.content_hash == content_hash)
        .limit(1)
    )
    submission = PromptSubmission(user=user, session_id=request.session_id, content_hash=content_hash)
    db.add(submission)
    db.flush()

    new_facts = save_facts(db, submission, extract_facts(request.masked_prompt, str(submission.id)))
    worst, evidence, events = None, [], []
    if new_facts:
        rows = related_facts(db, new_facts)
        new_ids = {f.id for f in new_facts}
        events = describe(new_facts, [f for f in rows if f.id not in new_ids])
        # Keep one copy of each fact, so repeating it does not raise the risk
        evidence = list({triple(f): f for f in rows}.values())
        # Only count inferences that this prompt contributes to
        results = [r for r in assess(evidence) if new_ids & set(r["fact_ids"])]
        worst = max(results, key=lambda r: r["score"], default=None)

    score = worst["score"] if worst else 0
    decision = "block" if score >= BLOCK_AT else "warn" if score >= WARN_AT else "allow"
    sent = decision == "allow" or (decision == "warn" and request.confirm)
    # Only sent prompts count as leaked information later
    submission.status = "allowed" if sent else "held" if decision == "block" else "pending"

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
        if decision != "allow" and not already_alerted:
            db.add(Alert(assessment=assessment))

    db.commit()

    response = PromptCheckResponse(decision=decision, risk_score=score, events=events)
    if sent:
        response.ai_response = f'(Simulated AI reply) Received: "{request.masked_prompt}"'
    if decision != "allow":
        events.append("Potential sensitive combination detected")
        response.events = events
        response.warning = "Combined with earlier prompts, this could reveal a confidential plan."
        response.safer_prompt = re.sub(r"\[[A-Z]+_\d+\]", "[redacted]", request.masked_prompt)
    return response
