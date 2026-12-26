from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# Load pretrained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def split_text(pages, chunk_size=500, overlap=100):
    chunks = []

    for page in pages:
        text = page["text"]
        page_number = page["page"]

        start = 0

        while start < len(text):
            end = start + chunk_size

            chunk = text[start:end].strip()

            if chunk:
                chunks.append({
                    "text": chunk,
                    "page": page_number
                })

            start += chunk_size - overlap

    return chunks


def create_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(texts)

    return np.array(embeddings, dtype="float32")


def create_faiss_index(embeddings):
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)

    return index


def search_chunks(question, index, chunks, top_k=3):
    question_embedding = model.encode([question])

    question_embedding = np.array(
        question_embedding,
        dtype="float32"
    )

    distances, indices = index.search(question_embedding, top_k)

    results = []

    for i in indices[0]:
        if i != -1:
            results.append(chunks[i])

    return results