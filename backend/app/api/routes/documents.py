import logging
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException, status
from app.api.dependencies import get_current_user
from app.services.doc_service import (
    upload_document,
    get_all_documents,
    get_document,
    delete_document
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/documents", tags=["Documents"])


# ---------------------------
# Upload PDF
# ---------------------------
@router.post("/upload")
async def upload_pdf(
    file: UploadFile = File(...),
    user_id: str = Depends(get_current_user)
):
    try:
        file_bytes = await file.read()
        result = upload_document(file_bytes, file.filename, user_id)
        return result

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


# ---------------------------
# Get All Documents
# ---------------------------
@router.get("/")
async def get_documents(user_id: str = Depends(get_current_user)):
    try:
        return get_all_documents(user_id)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ---------------------------
# Get Single Document
# ---------------------------
@router.get("/{doc_id}")
async def get_single_document(
    doc_id: str,
    user_id: str = Depends(get_current_user)
):
    try:
        return get_document(doc_id, user_id)

    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ---------------------------
# Delete Document
# ---------------------------
@router.delete("/{doc_id}")
async def remove_document(
    doc_id: str,
    user_id: str = Depends(get_current_user)
):
    try:
        return delete_document(doc_id, user_id)

    except RuntimeError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )