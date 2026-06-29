from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class EvalResponse(BaseModel):
    question: str
    answer: str
    faithfulness_score: float
    relevancy_score: float
    hallucination: bool
    overall_score: float

class DocumentResponse(BaseModel):
    id: str
    filename: str
    pages: int
    upload_date: datetime
    status: str
    avg_score: Optional[float] = None