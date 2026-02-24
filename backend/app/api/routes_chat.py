from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from app.models.schemas import ChatRequest
from app.services.orchestrator import StylistOrchestrator

router = APIRouter(tags=["chat"])
orchestrator = StylistOrchestrator()


@router.post("/chat/stream")
async def chat_stream(payload: ChatRequest) -> StreamingResponse:
    generator = orchestrator.stream_chat(payload)
    return StreamingResponse(
        generator,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
