from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Fact, PromptSubmission
from app.schemas import GraphEdge, GraphNode, GraphOut
from app.security import require
from app.services.pipeline import show

router = APIRouter(tags=["graph"], dependencies=[Depends(require("security"))])


@router.get("/api/graph", response_model=GraphOut)
def get_graph(db: Session = Depends(get_db)):
    facts = db.scalars(
        select(Fact)
        .join(Fact.submission)
        .where(PromptSubmission.status == "allowed")
        .order_by(Fact.id.desc())
        .limit(200)
    ).all()
    latest = facts[0].submission_id if facts else None

    nodes, edges = {}, {}
    for f in reversed(facts):
        new = f.submission_id == latest
        source, target = show(f.subject.name), show(f.object_entity.name)
        for name in (source, target):
            nodes.setdefault(name, GraphNode(id=name, isNew=new))
        edges.setdefault((source, target), GraphEdge(source=source, target=target, isNew=new))
    return GraphOut(nodes=list(nodes.values()), edges=list(edges.values()))
