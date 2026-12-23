from fastapi import FastAPI
from pydantic import BaseModel
from rag import ask
from agent import chat

api = FastAPI(title="ASTU Study Companion API")


class Question(BaseModel):
    question: str


class ChatIn(BaseModel):
    session_id: str
    message: str


@api.get("/")
def health():
    return {"status": "ok"}


# Old endpoint: plain RAG (kept so nothing breaks)
@api.post("/ask")
def ask_endpoint(body: Question):
    answer, sources = ask(body.question)
    return {
        "answer": answer,
        "sources": [{"score": score, "text": text[:300]} for score, text in sources],
    }


# New endpoint: the agent
@api.post("/chat")
async def chat_endpoint(body: ChatIn):
    reply = await chat(body.session_id, body.message)
    return {"reply": reply}