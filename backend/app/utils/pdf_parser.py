import PyPDF2
import io

MAX_PAGES = 50  

def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, int]:
    pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
    
    total_pages = len(pdf_reader.pages)
    full_text = ""
    
    pages_to_read = min(total_pages, MAX_PAGES)
    
    for i in range(pages_to_read):
        full_text += pdf_reader.pages[i].extract_text() + "\n"
    
    return full_text, total_pages