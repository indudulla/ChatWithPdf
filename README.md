ChatWithPdf – AI-Powered PDF Question Answering

An AI-powered web application that allows users to upload PDF documents and ask questions about their content. The application uses Gemini AI, semantic search, and vector embeddings to retrieve relevant information and generate context-aware answers directly from the uploaded PDF.

🚀 Live Demo

Frontend: "ChatWithPdf" (https://chatwithpdf.vercel.app)

Backend API: https://chatwithpdf-ac6g.onrender.com

API Documentation: https://chatwithpdf-ac6g.onrender.com/docs

✨ Features

- PDF Upload: Upload PDF documents through a simple web interface.
- Text Extraction: Extract text from PDF documents using PyMuPDF.
- Text Chunking: Split extracted text into smaller chunks for efficient processing.
- Semantic Search: Find relevant PDF content using Gemini embeddings and FAISS.
- AI-Powered Answers: Generate natural-language answers using the Gemini API.
- Source References: Display source page numbers and relevant text passages.
- Chat History: View previous questions and answers during a session.
- Error Handling: Handle invalid PDFs, empty questions, and unavailable information.

🛠️ Tech Stack

Component| Technology
Frontend| React.js
Frontend Build Tool| Vite
Backend| Python
Backend Framework| FastAPI
PDF Processing| PyMuPDF
Embedding Model| Gemini Embedding ("gemini-embedding-001")
Vector Search| FAISS
AI Answer Generation| Google Gemini API
Environment Variables| python-dotenv
Deployment – Frontend| Vercel
Deployment – Backend| Render
Version Control| Git & GitHub

📂 Project Structure

ChatWithPdf/
│
├── backend/
│   ├── main.py
│   ├── pdf_processor.py
│   ├── gemini_service.py
│   ├── requirements.txt
│   ├── .env
│   └── .env.example
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   └── package-lock.json
│
├── .gitignore
└── README.md

⚙️ How It Works

1. The user uploads a PDF through the React frontend.
2. The FastAPI backend receives the PDF.
3. PyMuPDF extracts text from the document.
4. Extracted text is divided into smaller chunks.
5. Gemini Embeddings converts the chunks into numerical vectors.
6. FAISS stores the vectors and performs similarity search.
7. When the user asks a question, the question is converted into an embedding.
8. FAISS retrieves the most relevant PDF chunks.
9. The retrieved context is passed to Gemini for answer generation.
10. The frontend displays the answer along with source page numbers and passages.

💻 Run Locally

Prerequisites

- Python 3.10+
- Node.js and npm
- Google Gemini API key

1. Clone the Repository

git clone https://github.com/indudulla/ChatWithPdf.git
cd ChatWithPdf

2. Backend Setup

cd backend

Create a virtual environment:

python -m venv venv

Activate it on Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Create a ".env" file inside the backend folder:

GEMINI_API_KEY=your_api_key_here

Replace the placeholder with your own Gemini API key.

Start the backend:

uvicorn main:app --reload

Backend URL:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

3. Frontend Setup

Open another terminal:

cd frontend

Install dependencies:

npm install

Create a ".env" file inside the frontend folder:

VITE_API_URL=http://127.0.0.1:8000

Start the frontend:

npm run dev

Open the local URL displayed in your terminal, usually:

http://localhost:5173

🔐 Environment Variables

The application uses environment variables to keep API credentials private.

Backend – "backend/.env"

GEMINI_API_KEY=your_api_key_here

Frontend – "frontend/.env"

VITE_API_URL=http://127.0.0.1:8000

Never upload your actual ".env" files or API keys to GitHub.

☁️ Deployment

The application is deployed using:

- Vercel: Hosts the React frontend.
- Render: Hosts the FastAPI backend.

The frontend communicates with the deployed backend through the "VITE_API_URL" environment variable.

🔮 Future Improvements

- User authentication and individual chat sessions.
- Support for multiple PDF documents.
- Persistent chat history.
- PDF download and document management.
- Improved document retrieval and answer accuracy.
- Better handling of scanned PDFs using OCR.
- Production-ready storage and session management.

👩‍💻 Author

Indu Dulla

GitHub: "@indudulla" (https://github.com/indudulla)

---

⭐ If you find this project interesting, consider giving the repository a star!
