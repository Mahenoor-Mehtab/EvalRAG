import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from app.api.dependencies import get_current_user
from app.config.database import supabase

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/results", tags=["Results"])


# ---------------------------
# Get All Results for User
# ---------------------------
@router.get("/")
async def get_all_results(
    user_id: str = Depends(get_current_user),
    filter: str = Query(default="all")  # all | good | average | poor
):
    try:
        query = supabase.table("questions")\
            .select("*, documents(filename)")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)

        # Filter by score
        if filter == "good":
            query = query.gte("overall_score", 80)
        elif filter == "average":
            query = query.gte("overall_score", 60).lt("overall_score", 80)
        elif filter == "poor":
            query = query.lt("overall_score", 60)

        response = query.execute()
        return response.data or []

    except Exception as e:
        logger.error(f"Results fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while fetching results"
        )


# ---------------------------
# Get Dashboard Stats
# ---------------------------
@router.get("/stats")
async def get_stats(user_id: str = Depends(get_current_user)):
    try:
        # Total documents
        docs = supabase.table("documents")\
            .select("id", count="exact")\
            .eq("user_id", user_id)\
            .execute()

        # Total questions
        questions = supabase.table("questions")\
            .select("overall_score")\
            .eq("user_id", user_id)\
            .execute()

        data = questions.data or []
        total_questions = len(data)

        avg_score = round(
            sum(q["overall_score"] for q in data) / total_questions, 2
        ) if total_questions > 0 else 0.0

        good = len([q for q in data if q["overall_score"] >= 80])
        average = len([q for q in data if 60 <= q["overall_score"] < 80])
        poor = len([q for q in data if q["overall_score"] < 60])

        return {
            "total_documents": docs.count or 0,
            "total_questions": total_questions,
            "average_score": avg_score,
            "good": good,
            "average": average,
            "poor": poor
        }

    except Exception as e:
        logger.error(f"Stats fetch error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while fetching stats"
        )