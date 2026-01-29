from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uuid

from app.chatbot import chat_with_doctor

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

class Query(BaseModel):
    message: str
    session_id: str | None = None

@app.post("/chat")
async def chat(query: Query):
    session_id = query.session_id or str(uuid.uuid4())
    result = await chat_with_doctor(session_id, query.message)
    # Ensure result is merged with session_id
    response_data = {**result, "session_id": session_id}
    return response_data
