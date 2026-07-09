import logging
from fastapi import Header, HTTPException, status
from clerk_backend_api import Clerk
from app.config.settings import settings

logger = logging.getLogger(__name__)

clerk = Clerk(bearer_auth=settings.CLERK_SECRET_KEY)


# ---------------------------
# Verify Clerk Token
# ---------------------------
async def get_current_user(authorization: str = Header(...)) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is missing or invalid"
        )

    token = authorization.split(" ")[1]

    try:
        payload = clerk.verify_token(token)

        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User ID not found in token"
            )

        return user_id

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token verification error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )