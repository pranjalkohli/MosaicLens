
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas import PromptCheckRequest, PromptCheckResponse
from app.security import require
from app.services.pipeline import check_prompt

router = APIRouter(tags=["prompts"], dependencies=[Depends(require("employee"))])


@router.post("/api/submit", response_model=PromptCheckResponse)
@router.post("/prompts/check", response_model=PromptCheckResponse)
def check(request: PromptCheckRequest, db: Session = Depends(get_db)):
    return check_prompt(db, request)
