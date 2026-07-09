import uuid
import logging
from app.config.database import supabase
from app.utils.pdf_parser import extract_text_from_pdf
from app.services.rag_service import store_in_chromadb

logger = logging.getLogger(__name__)


# ---------------------------
# Upload Document
# ---------------------------
def upload_document(file_bytes: bytes, filename: str, user_id: str) -> dict:
    if not file_bytes:
        raise ValueError("File is empty")

    if not filename or not filename.endswith(".pdf"):
        raise ValueError("Only PDF files are allowed")

    if len(file_bytes) > 10 * 1024 * 1024:  # 10MB limit
        raise ValueError("File size must not exceed 10MB")

    if not user_id:
        raise ValueError("User ID is missing")

    try:
        doc_id = str(uuid.uuid4())

        supabase.table("documents").insert({
            "id": doc_id,
            "user_id": user_id,
            "filename": filename,
            "status": "processing"
        }).execute()

        text, total_pages = extract_text_from_pdf(file_bytes)

        store_in_chromadb(text, doc_id)

        supabase.table("documents").update({
            "status": "ready",
            "pages": total_pages
        }).eq("id", doc_id).execute()

        logger.info(f"Document uploaded successfully: {doc_id}")

        return {
            "document_id": doc_id,
            "filename": filename,
            "pages": total_pages,
            "status": "ready"
        }

    except ValueError:
        raise
    except Exception as e:
        logger.error(f"Document upload error: {str(e)}")

        if 'doc_id' in locals():
            supabase.table("documents").update({
                "status": "failed"
            }).eq("id", doc_id).execute()

        raise RuntimeError(f"An error occurred while uploading the document: {str(e)}")


# ---------------------------
# Get All Documents
# ---------------------------
def get_all_documents(user_id: str) -> list:
    if not user_id:
        raise ValueError("User ID is missing")

    try:
        response = supabase.table("documents")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("upload_date", desc=True)\
            .execute()

        return response.data or []

    except Exception as e:
        logger.error(f"Error fetching documents: {str(e)}")
        raise RuntimeError(f"An error occurred while fetching documents: {str(e)}")


# ---------------------------
# Get Single Document
# ---------------------------
def get_document(doc_id: str, user_id: str) -> dict:
    if not doc_id or not user_id:
        raise ValueError("Document ID or User ID is missing")

    try:
        response = supabase.table("documents")\
            .select("*")\
            .eq("id", doc_id)\
            .eq("user_id", user_id)\
            .single()\
            .execute()

        if not response.data:
            raise RuntimeError("Document not found")

        return response.data

    except RuntimeError:
        raise
    except Exception as e:
        logger.error(f"Error fetching document: {str(e)}")
        raise RuntimeError(f"An error occurred while fetching the document: {str(e)}")


# ---------------------------
# Delete Document
# ---------------------------
def delete_document(doc_id: str, user_id: str) -> dict:
    if not doc_id or not user_id:
        raise ValueError("Document ID or User ID is missing")

    try:
        get_document(doc_id, user_id)

        supabase.table("documents")\
            .delete()\
            .eq("id", doc_id)\
            .eq("user_id", user_id)\
            .execute()

        logger.info(f"Document deleted successfully: {doc_id}")
        return {"message": "Document deleted successfully"}

    except RuntimeError:
        raise
    except Exception as e:
        logger.error(f"Error deleting document: {str(e)}")
        raise RuntimeError(f"An error occurred while deleting the document: {str(e)}")