from fastapi import WebSocket, WebSocketDisconnect
from pydantic import ValidationError

from app.models.schemas import WebSocketAckEvent, WebSocketChatRequest, WebSocketErrorEvent
from app.services.chat_service import ChatService


class WebSocketChatService:
    def __init__(self) -> None:
        self.chat_service = ChatService()

    async def handle_connection(self, websocket: WebSocket) -> None:
        await websocket.accept()
        while True:
            try:
                payload = await websocket.receive_json()
            except WebSocketDisconnect:
                break
            except Exception:
                await websocket.send_json(
                    WebSocketErrorEvent(message="Invalid WebSocket payload. Expected JSON.").model_dump()
                )
                continue

            try:
                request = WebSocketChatRequest.model_validate(payload)
            except ValidationError as exc:
                await websocket.send_json(
                    WebSocketErrorEvent(message=f"Invalid chat request: {exc.errors()}").model_dump()
                )
                continue

            await websocket.send_json(WebSocketAckEvent().model_dump())
            try:
                async for event in self.chat_service.stream_chat_events(request.to_chat_request()):
                    await websocket.send_json(event)
            except WebSocketDisconnect:
                break
