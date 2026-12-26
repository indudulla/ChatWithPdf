from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import fitz

from pdf_processor import (
    split_text,
    create_embeddings,
    create_faiss_index
)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store the uploaded PDF's data
pdf_chunks = []
faiss_index = None
uploaded_filename = None


@app.get("/")
def home():
    return {
        "message": "Chat with PDF Backend is running!"
    }


@app.post("/upload-pdf")
async def upload_pdf(file: UploadFile = File(...)):
    global pdf_chunks, faiss_index, uploaded_filename

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF file."
        )

    contents = await file.read()

    try:
        document = fitz.open(
            stream=contents,
            filetype="pdf"
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Could not read this PDF."
        )

    pages = []

    for page_number, page in enumerate(document, start=1):
        text = page.get_text()

        if text.strip():
            pages.append({
                "page": page_number,
                "text": text
            })

    total_pages = len(document)
    document.close()

    if not pages:
        raise HTTPException(
            status_code=400,
            detail="No readable text found in this PDF."
        )

    # Split PDF text into chunks
    pdf_chunks = split_text(pages)

    # Convert chunks into embeddings
    embeddings = create_embeddings(pdf_chunks)

    # Create searchable FAISS index
    faiss_index = create_faiss_index(embeddings)

    uploaded_filename = file.filename

    return {
        "filename": uploaded_filename,
        "total_pages": total_pages,
        "pages_with_text": len(pages),
        "total_chunks": len(pdf_chunks),
        "message": "PDF processed and ready for questions!"
    }