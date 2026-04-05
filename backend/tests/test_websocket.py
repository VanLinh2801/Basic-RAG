from collections.abc import AsyncIterator

from fastapi.testclient import TestClient

from app.api.routes import get_websocket_chat_service
from app.main import create_app
from app.models.schemas import ChatRequest
from app.services.chat_service import ChatService
from app.services.websocket_chat_service import WebSocketChatService


class StubChatService(ChatService):
    async def stream_chat_events(self, payload: ChatRequest) -> AsyncIterator[dict]:
        yield {"type": "token", "token": f"echo:{payload.message}"}
        yield {"type": "done", "sources": [], "retrieval": [], "grounded": False, "usage": None}


class ErrorChatService(ChatService):
    async def stream_chat_events(self, payload: ChatRequest) -> AsyncIterator[dict]:
        yield {"type": "error", "message": "Chat provider or vector store is unavailable."}


def _client_with_service(chat_service: ChatService) -> TestClient:
    app = create_app()

    def override_websocket_service() -> WebSocketChatService:
        service = WebSocketChatService()
        service.chat_service = chat_service
        return service

    app.dependency_overrides[get_websocket_chat_service] = override_websocket_service
    return TestClient(app)


def test_websocket_chat_streams_ack_token_done() -> None:
    client = _client_with_service(StubChatService())

    with client.websocket_connect("/ws/chat") as websocket:
        websocket.send_json({"type": "chat", "message": "hello", "history": []})
        assert websocket.receive_json() == {"type": "ack"}
        assert websocket.receive_json() == {"type": "token", "token": "echo:hello"}
        assert websocket.receive_json() == {
            "type": "done",
            "sources": [],
            "retrieval": [],
            "grounded": False,
            "usage": None,
        }


def test_websocket_chat_returns_validation_error() -> None:
    client = _client_with_service(StubChatService())

    with client.websocket_connect("/ws/chat") as websocket:
        websocket.send_json({"type": "chat", "history": []})
        response = websocket.receive_json()
        assert response["type"] == "error"
        assert "Invalid chat request" in response["message"]


def test_websocket_chat_allows_follow_up_after_error() -> None:
    client = _client_with_service(ErrorChatService())

    with client.websocket_connect("/ws/chat") as websocket:
        websocket.send_json({"type": "chat", "message": "hello", "history": []})
        assert websocket.receive_json() == {"type": "ack"}
        assert websocket.receive_json() == {
            "type": "error",
            "message": "Chat provider or vector store is unavailable.",
        }


def test_websocket_chat_handles_multiple_messages_on_same_connection() -> None:
    client = _client_with_service(StubChatService())

    with client.websocket_connect("/ws/chat") as websocket:
        websocket.send_json({"type": "chat", "message": "first", "history": []})
        assert websocket.receive_json() == {"type": "ack"}
        assert websocket.receive_json() == {"type": "token", "token": "echo:first"}
        assert websocket.receive_json()["type"] == "done"

        websocket.send_json({"type": "chat", "message": "second", "history": []})
        assert websocket.receive_json() == {"type": "ack"}
        assert websocket.receive_json() == {"type": "token", "token": "echo:second"}
        assert websocket.receive_json()["type"] == "done"
