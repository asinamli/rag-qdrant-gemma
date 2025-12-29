from fastapi import FastAPI
from pydantic import BaseModel
from rag_llm import ask   

app = FastAPI()

class Question(BaseModel):
    question: str

@app.post("/ask")
def ask_question(q: Question):
    answer, sources, duration = ask(q.question)

    return {
        "answer": answer,
        "sources": sources,
        "duration": duration
    }
