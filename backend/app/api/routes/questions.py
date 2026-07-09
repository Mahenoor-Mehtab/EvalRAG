import logging
from fastapi import APIRouter, Depends, HTTPException, status
from app.api.dependencies import get_current_user
from app.models.request import QuestionRequest
from app.services.rag_service import get_answer
from app.services.eval_service import evaluate_answer
from app.config.database import supabase

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/questions", tags=["Questions"])


# ---------------------------
# Ask Question
# ---------------------------
@router.post("/ask")
async def ask_question(
    request: QuestionRequest,
    user_id: str = Depends(get_current_user)
):
    try:
        # Get answer from RAG
        answer, context_chunks = get_answer(request.question, request.document_id)

        # Evaluate answer
        evaluation = evaluate_answer(request.question, answer, context_chunks)

        # Save to Supabase
        supabase.table("questions").insert({
            "user_id": user_id,
            "document_id": request.document_id,
            "question": request.question,
            "answer": answer,
            "faithfulness_score": evaluation["faithfulness_score"],
            "relevancy_score": evaluation["relevancy_score"],
            "hallucination": evaluation["hallucination"],
            "overall_score": evaluation["overall_score"]
        }).execute()

        return {
            "question": request.question,
            "answer": answer,
            "evaluation": evaluation
        }

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Ask question error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while processing your question"
        )


# ---------------------------
# Get Q&A History for a Document
# ---------------------------
@router.get("/history/{doc_id}")
async def get_question_history(
    doc_id: str,
    user_id: str = Depends(get_current_user)
):
    try:
        response = supabase.table("questions")\
            .select("*")\
            .eq("document_id", doc_id)\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .execute()

        return response.data or []

    except Exception as e:
        logger.error(f"History fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while fetching question history"
        )


# ---------------------------
# Export Q&A as CSV
# ---------------------------
@router.get("/export/{doc_id}")
async def export_questions(
    doc_id: str,
    user_id: str = Depends(get_current_user)
):
    try:
        response = supabase.table("questions")\
            .select("*")\
            .eq("document_id", doc_id)\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .execute()

        data = response.data or []

        if not data:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="No questions found for this document"
            )

        # CSV banao
        import csv
        import io
        from fastapi.responses import StreamingResponse

        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=[
            "question", "answer", "faithfulness_score",
            "relevancy_score", "hallucination", "overall_score", "created_at"
        ])
        writer.writeheader()
        writer.writerows(data)

        output.seek(0)
        return StreamingResponse(
            iter([output.getvalue()]),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=questions_{doc_id}.csv"}
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Export error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while exporting questions"
        )