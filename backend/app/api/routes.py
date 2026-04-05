from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, WebSocket
from fastapi.responses import StreamingResponse

from app.core.exceptions import ExternalServiceError
from app.models.schemas import ChatRequest, ChatResponse, FolderScanRequest, HealthResponse, IngestResponse
from app.services.chat_service import ChatService
from app.services.health_service import HealthService
from app.services.ingest_service import IngestService
from app.services.websocket_chat_service import WebSocketChatService

router = APIRouter()


def get_ingest_service() -> IngestService:
    return IngestService()


def get_chat_service() -> ChatService:
    return ChatService()


def get_health_service() -> HealthService:
    return HealthService()


def get_websocket_chat_service() -> WebSocketChatService:
    return WebSocketChatService()


@router.get("/health", response_model=HealthResponse)
async def health(service: HealthService = Depends(get_health_service)) -> HealthResponse:
    return await service.get_health()


@router.post("/ingest/upload", response_model=IngestResponse)
async def ingest_upload(
    files: list[UploadFile] = File(...),
    service: IngestService = Depends(get_ingest_service),
) -> IngestResponse:
    if not files:
        raise HTTPException(status_code=400, detail="At least one file is required.")
    try:
        return await service.ingest_uploads(files)
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/ingest/scan", response_model=IngestResponse)
async def ingest_scan(
    payload: FolderScanRequest,
    service: IngestService = Depends(get_ingest_service),
) -> IngestResponse:
    try:
        return await service.ingest_folder(payload.path)
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/chat", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    service: ChatService = Depends(get_chat_service),
):
    if payload.stream:
        stream = service.stream_chat(payload)
        return StreamingResponse(stream, media_type="text/event-stream")
    try:
        return await service.chat(payload)
    except ExternalServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.websocket("/ws/chat")
async def websocket_chat(
    websocket: WebSocket,
    service: WebSocketChatService = Depends(get_websocket_chat_service),
) -> None:
    await service.handle_connection(websocket)
