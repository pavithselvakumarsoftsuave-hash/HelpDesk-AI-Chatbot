import logging

from fastapi import APIRouter
from openai import APIError

from src.agent.diagnostic_agent import handle_message
from src.chat.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


@router.get("/health")
def health():
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        result = handle_message(request.session_id, request.message)
    except APIError:
        logger.exception("LLM provider request failed")
        return ChatResponse(
            reply="I'm having trouble responding right now. Please try again in a moment.",
            resolved=False,
        )

    return ChatResponse(
        reply=result.reply,
        resolved=result.resolved,
        ticket_id=result.ticket_id,
    )
