from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from file_reader import read_all_documents
from chunker import chunk_mevzuat

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/chunk-test")
def chunk_test():
    text = read_all_documents()
    chunks = chunk_mevzuat(text)

    return {
        "total_chunks": len(chunks),
        "sample_chunks": chunks[:3]
    }
