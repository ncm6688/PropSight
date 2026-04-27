import os
import hashlib
from dotenv import load_dotenv
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_pinecone import PineconeVectorStore
from mock_data import MOCK_ARTICLES

load_dotenv()

INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

seen_hashes = set()

def get_hash(text: str) -> str:
    return hashlib.md5(text.encode()).hexdigest()

def ingest():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    vectorstore = PineconeVectorStore(
        index_name=INDEX_NAME,
        embedding=embeddings,
    )

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    for article in MOCK_ARTICLES:
        text = article["text"]
        url = article["url"]

        h = get_hash(text)
        if h in seen_hashes:
            print(f"Duplicate, skipping {url}")
            continue
        seen_hashes.add(h)

        chunks = splitter.split_text(text)

        vectorstore.add_texts(
            texts=chunks,
            metadatas=[{"source": url}] * len(chunks)
        )

        print(f"Added {len(chunks)} chunks from {url}")

    print("Ingest complete.")

if __name__ == "__main__":
    ingest()