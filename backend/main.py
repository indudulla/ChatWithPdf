from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import fitz
import traceback

from pdf_processor import (
    split_text,
    create_embeddings,
    create_faiss_index,
    search_chunks
)

from gemini_service import generate_answer


app = FastAPI()


# Allow React frontend to communicate with FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Store uploaded PDF data
pdf_chunks = []
faiss_index = None
uploaded_filename = None


# Request model for questions
class QuestionRequest(BaseModel):
    question: str


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Chat with PDF Backend is running!"
    }


# Upload PDF endpoint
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

    # Generate embeddings
    embeddings = create_embeddings(pdf_chunks)

    # Create FAISS index
    faiss_index = create_faiss_index(embeddings)

    uploaded_filename = file.filename

    return {
        "filename": uploaded_filename,
        "total_pages": total_pages,
        "pages_with_text": len(pages),
        "total_chunks": len(pdf_chunks),
        "text_preview": pages[0]["text"][:500],
        "message": "PDF processed and ready for questions!"
    }


# Ask question endpoint
@app.post("/ask")
async def ask_question(request: QuestionRequest):

    if faiss_index is None or not pdf_chunks:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF first."
        )

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Please enter a question."
        )

    try:

        # Search for relevant PDF chunks
        relevant_chunks = search_chunks(
            question,
            faiss_index,
            pdf_chunks,
            top_k=5
        )

        if not relevant_chunks:
            raise HTTPException(
                status_code=404,
                detail="No relevant information found in the PDF."
            )

        # Prepare context for Gemini
        context = "\n\n".join(
            [
                f"Page {chunk['page']}: {chunk['text']}"
                for chunk in relevant_chunks
            ]
        )

        # Generate answer using Gemini
        answer = generate_answer(
            question,
            context
        )

        # Get source page numbers
        source_pages = sorted(
            set(
                chunk["page"]
                for chunk in relevant_chunks
            )
        )

        # Return answer and source passages
        return {
            "question": question,
            "answer": answer,
            "source_pages": source_pages,
            "sources": [
                {
                    "page": chunk["page"],
                    "text": chunk["text"]
                }
                for chunk in relevant_chunks
            ]
        }

    except HTTPException:
        raise

    except Exception as e:

        print("\nERROR IN /ask ENDPOINT:")

        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {str(e)}"
        )