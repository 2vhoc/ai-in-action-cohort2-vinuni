from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from config import LabConfig, load_config
from live_chat import invoke_chat_model
from memory_store import estimate_tokens
from model_provider import build_chat_model


@dataclass
class SessionState:
    messages: list[dict[str, str]] = field(default_factory=list)
    token_usage: int = 0
    prompt_tokens_processed: int = 0


class BaselineAgent:
    """Agent A: within-session memory only, no persistent User.md."""

    def __init__(self, config: LabConfig | None = None, force_offline: bool = False) -> None:
        self.config = config or load_config()
        self.force_offline = force_offline
        self.sessions: dict[str, SessionState] = {}
        self.chat_model = None
        if not self.force_offline:
            self.chat_model = self._maybe_build_chat_model()

    def reply(self, user_id: str, thread_id: str, message: str) -> dict[str, Any]:
        if self.chat_model is not None:
            return self._reply_live(thread_id, message)
        return self._reply_offline(thread_id, message)

    def token_usage(self, thread_id: str) -> int:
        session = self.sessions.get(thread_id)
        return session.token_usage if session else 0

    def prompt_token_usage(self, thread_id: str) -> int:
        session = self.sessions.get(thread_id)
        return session.prompt_tokens_processed if session else 0

    def compaction_count(self, thread_id: str) -> int:
        return 0

    def _session(self, thread_id: str) -> SessionState:
        if thread_id not in self.sessions:
            self.sessions[thread_id] = SessionState()
        return self.sessions[thread_id]

    def _session_context_text(self, session: SessionState) -> str:
        return "\n".join(f"{msg['role']}: {msg['content']}" for msg in session.messages)

    def _offline_response(self, session: SessionState, message: str) -> str:
        low = message.lower()
        if "?" not in low:
            return "Đã ghi nhận."

        for msg in reversed(session.messages):
            if msg["role"] != "user":
                continue
            text = msg["content"]
            text_low = text.lower()
            if "tên là" in text_low or "tên mình là" in text_low:
                if "tên" in low:
                    for marker in ("tên mình là ", "tên là "):
                        if marker in text_low:
                            idx = text_low.find(marker)
                            name = text[idx + len(marker) :].split(".")[0].split(",")[0].strip()
                            return f"Tên bạn là {name}."
            if "?" in text_low:
                continue
        return "Mình chưa có đủ thông tin trong phiên này."

    def _reply_live(self, thread_id: str, message: str) -> dict[str, Any]:
        session = self._session(thread_id)
        prompt_tokens = estimate_tokens(self._session_context_text(session) + message)
        session.prompt_tokens_processed += prompt_tokens

        system_prompt = (
            "Bạn là trợ lý AI tiếng Việt. Chỉ sử dụng lịch sử trong phiên chat hiện tại. "
            "Trả lời ngắn gọn, rõ ràng."
        )
        response = invoke_chat_model(self.chat_model, system_prompt, session.messages, message)

        session.messages.append({"role": "user", "content": message})
        session.messages.append({"role": "assistant", "content": response})

        output_tokens = estimate_tokens(response)
        session.token_usage += output_tokens

        return {
            "response": response,
            "agent_tokens": output_tokens,
            "prompt_tokens": prompt_tokens,
        }

    def _reply_offline(self, thread_id: str, message: str) -> dict[str, Any]:
        session = self._session(thread_id)
        prompt_tokens = estimate_tokens(self._session_context_text(session) + message)
        session.prompt_tokens_processed += prompt_tokens

        session.messages.append({"role": "user", "content": message})
        response = self._offline_response(session, message)
        session.messages.append({"role": "assistant", "content": response})

        output_tokens = estimate_tokens(response)
        session.token_usage += output_tokens

        return {
            "response": response,
            "agent_tokens": output_tokens,
            "prompt_tokens": prompt_tokens,
        }

    def _maybe_build_chat_model(self):
        if not self.config.model.api_key:
            return None
        try:
            return build_chat_model(self.config.model)
        except Exception:
            return None
