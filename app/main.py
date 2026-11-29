"""
main.py — FastAPI entry point do YouShop Creator Bot.

Endpoints:
  GET   /                          → health check
  POST  /chat                      → conversa com o agente
  GET   /creators                  → lista creators (apenas para demo/debug)
  GET   /admin/unanswered          → lista perguntas escaladas e não resolvidas
  PATCH /admin/unanswered/{id}/resolve → marca uma pergunta como resolvida
"""

import os
from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from app.agent import get_response
from app.database import (
    init_db,
    save_message,
    save_unanswered_question,
    list_unanswered_questions,
    resolve_unanswered_question,
)

app = FastAPI(
    title="YouShop Creator Bot API",
    description="Assistente de IA para responder dúvidas de creators da YouShop",
    version="1.0.0",
)


@app.on_event("startup")
def on_startup():
    init_db()

# CORS — permite o frontend (Cloudflare Pages) chamar a API
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:3000,http://localhost:5500,http://127.0.0.1:5500,https://*.pages.dev"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Em produção, trocar por ALLOWED_ORIGINS
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


# --- Modelos de dados ---

class Message(BaseModel):
    role: str  # "user" ou "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    conversation_history: list[Message] = []
    username: Optional[str] = None  # Para personalizar com dados do creator
    session_id: Optional[str] = None  # Agrupa mensagens de uma mesma conversa


class QuickLink(BaseModel):
    label: str
    path: str
    hint: str


class ChatResponse(BaseModel):
    answer: str
    escalated: bool = False
    creator_data_used: bool = False
    quick_link: Optional[QuickLink] = None


class UnansweredQuestion(BaseModel):
    id: int
    pergunta: str
    resposta_do_bot: str
    timestamp: str
    resolvida: bool


# --- Endpoints ---

@app.get("/")
def root():
    return {
        "status": "online",
        "service": "YouShop Creator Bot",
        "version": "1.0.0",
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """
    Recebe uma mensagem do creator e retorna a resposta do agente.

    - message: Pergunta do creator
    - conversation_history: Histórico da conversa para manter contexto
    - username: Nome de usuário no sistema YouShop (opcional, para dados personalizados)
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Mensagem não pode estar vazia.")

    if len(request.message) > 2000:
        raise HTTPException(status_code=400, detail="Mensagem muito longa (máx. 2000 caracteres).")

    history = [{"role": m.role, "content": m.content} for m in request.conversation_history]

    result = get_response(
        user_message=request.message,
        conversation_history=history,
        username=request.username,
    )

    save_message(request.session_id, "user", request.message)
    save_message(request.session_id, "assistant", result["answer"])

    if result["escalated"]:
        save_unanswered_question(request.message, result["answer"])

    return ChatResponse(
        answer=result["answer"],
        escalated=result["escalated"],
        creator_data_used=result["creator_data_used"],
        quick_link=result["quick_link"],
    )


@app.get("/creators")
def list_creators():
    """Lista creators simulados (apenas para demo)."""
    from app.data import _load_creators
    creators = _load_creators()
    # Retorna versão simplificada (sem dados bancários)
    return [
        {
            "id": c["id"],
            "nome": c["nome"],
            "usuario": c["usuario"],
            "nicho": c["nicho"],
            "seguidores": c["seguidores"],
            "produto_atual": c["produto_atual"],
            "comissao_percentual": c["comissao_percentual"],
        }
        for c in creators
    ]


@app.get("/admin/unanswered", response_model=list[UnansweredQuestion])
def get_unanswered_questions():
    """Lista perguntas escaladas para suporte humano, ainda não resolvidas."""
    return list_unanswered_questions()


@app.patch("/admin/unanswered/{question_id}/resolve")
def resolve_question(question_id: int):
    """Marca uma pergunta escalada como resolvida."""
    found = resolve_unanswered_question(question_id)
    if not found:
        raise HTTPException(status_code=404, detail="Pergunta não encontrada.")
    return {"status": "ok", "id": question_id, "resolvida": True}
