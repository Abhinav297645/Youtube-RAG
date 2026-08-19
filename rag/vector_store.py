import os
import time
from langchain_chroma import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from config import CHROMA_DIR, COLLECTION_NAME, GOOGLE_API_KEY, EMBEDDING_MODEL

os.makedirs(CHROMA_DIR, exist_ok=True)

_embeddings = None


def get_embeddings() -> GoogleGenerativeAIEmbeddings:
    global _embeddings
    if _embeddings is None:
        _embeddings = GoogleGenerativeAIEmbeddings(
            model=EMBEDDING_MODEL,
            google_api_key=GOOGLE_API_KEY,
        )
    return _embeddings


def get_store() -> Chroma:
    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=CHROMA_DIR,
    )


def video_already_indexed(video_id: str) -> bool:
    store = get_store()
    existing = store.get(where={"video_id": video_id}, limit=1)
    return len(existing.get("ids", [])) > 0


def build_vector_store(video_id: str, chunks: list[str], max_retries: int = 3):
    """Embed chunks and add to Chroma. Skips if video already indexed."""
    store = get_store()

    if video_already_indexed(video_id):
        return store

    metadatas = [{"video_id": video_id, "chunk_index": i} for i in range(len(chunks))]
    ids = [f"{video_id}_{i}" for i in range(len(chunks))]

    for attempt in range(max_retries):
        try:
            store.add_texts(texts=chunks, metadatas=metadatas, ids=ids)
            return store
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            wait = 2 ** attempt
            time.sleep(wait)

    return store


def load_vector_store(video_id: str):
    """Returns (store, filter_dict) for querying chunks scoped to one video."""
    store = get_store()
    return store, {"video_id": video_id}
