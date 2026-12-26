import os
import numpy as np
import faiss

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found.")

client = genai.Client(api_key=api_key)

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 768
BATCH_SIZE = 50


def split_text(pages, chunk_size=180, overlap=40):
    chunks = []

    for page in pages:
        text = page["text"]
        page_number = page["page"]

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


def normalize_embeddings(embeddings):
    embeddings = np.array(embeddings, dtype="float32")

    norms = np.linalg.norm(
        embeddings,
        axis=1,
        keepdims=True
    )

    norms[norms == 0] = 1.0

    return embeddings / norms


def create_embeddings(chunks):
    texts = [chunk["text"] for chunk in chunks]

    if not texts:
        raise ValueError("No text chunks available.")

    all_embeddings = []

    # Generate document embeddings in batches
    for start in range(0, len(texts), BATCH_SIZE):

        batch = texts[start:start + BATCH_SIZE]

        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type="RETRIEVAL_DOCUMENT",
                output_dimensionality=EMBEDDING_DIMENSION
            )
        )

        for embedding in response.embeddings:
            all_embeddings.append(embedding.values)

    return normalize_embeddings(all_embeddings)


def create_faiss_index(embeddings):
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    return index


def search_chunks(question, index, chunks, top_k=5):

    if index is None or index.ntotal == 0:
        return []

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=EMBEDDING_DIMENSION
        )
    )

    query_embedding = normalize_embeddings([
        response.embeddings[0].values
    ])

    actual_k = min(top_k, index.ntotal)

    scores, indices = index.search(
        query_embedding,
        actual_k
    )

    results = []

    for i in indices[0]:
        if i != -1:
            results.append(chunks[i])

    return results