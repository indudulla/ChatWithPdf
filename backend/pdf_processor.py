from sentence_transformers import SentenceTransformer
import faiss
import numpy as np

# Load pretrained embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


def split_text(pages, chunk_size=180, overlap=40):
    chunks = []

    for page in pages:
        text = page["text"]
        page_number = page["page"]

        # Split into words instead of cutting through sentences
        words = text.split()

        start = 0

        while start < len(words):
            end = start + chunk_size

            chunk = " ".join(words[start:end]).strip()

            if chunk:
                chunks.append({
                    "text": chunk,
                    "page": page_number
                })

            start += chunk_size - overlap

    return chunks


def create_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return np.array(embeddings, dtype="float32")


def create_faiss_index(embeddings):
    dimension = embeddings.shape[1]

    # Inner product on normalized vectors = cosine similarity
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def search_chunks(question, index, chunks, top_k=5):

    if index is None or index.ntotal == 0:
        return []

    # Generate normalized question embedding
    question_embedding = model.encode(
        [question],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    question_embedding = np.array(
        question_embedding,
        dtype="float32"
    )

    # Retrieve the most relevant chunks
    actual_k = min(top_k, index.ntotal)

    scores, indices = index.search(
        question_embedding,
        actual_k
    )

    results = []

    for i in indices[0]:
        if i != -1:
            results.append(chunks[i])

    return results