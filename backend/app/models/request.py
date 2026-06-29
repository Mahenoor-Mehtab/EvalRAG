from pydantic import BaseModel

class QuestionRequest(BaseModel):
    document_id: str
    question: str
    user_id: str      

class UploadRequest(BaseModel):
    user_id: str       
    filename: str