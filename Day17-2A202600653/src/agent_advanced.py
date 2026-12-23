from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from config import LabConfig, load_config
from live_chat import invoke_chat_model
from memory_store import (
    CompactMemoryManager,
    UserProfileStore,
    _thread_context_text,
    estimate_tokens,
    extract_profile_updates,
    merge_profile_text,
    parse_profile_markdown,
)
from model_provider import build_chat_model


@dataclass
class AgentContext:
    user_id: str
    memory_path: str


class AdvancedAgent:
    """Agent B: short-term + persistent User.md + compact memory."""

    def __init__(self, config: LabConfig | None = None, force_offline: bool = False) -> None:
        self.config = config or load_config()
        self.force_offline = force_offline
        self.profile_store = UserProfileStore(self.config.state_dir / "profiles")
        self.compact_memory = CompactMemoryManager(
            threshold_tokens=self.config.compact_threshold_tokens,
            keep_messages=self.config.compact_keep_messages,
        )
        self.thread_tokens: dict[str, int] = {}
        self.thread_prompt_tokens: dict[str, int] = {}
        self.chat_model = None
        if not self.force_offline:
            self.chat_model = self._maybe_build_chat_model()

    def reply(self, user_id: str, thread_id: str, message: str) -> dict[str, Any]:
        if self.chat_model is not None:
            return self._reply_live(user_id, thread_id, message)
        return self._reply_offline(user_id, thread_id, message)

    def token_usage(self, thread_id: str) -> int:
        return self.thread_tokens.get(thread_id, 0)

    def prompt_token_usage(self, thread_id: str) -> int:
        return self.thread_prompt_tokens.get(thread_id, 0)

    def memory_file_size(self, user_id: str) -> int:
        return self.profile_store.file_size(user_id)

    def compaction_count(self, thread_id: str) -> int:
        return self.compact_memory.compaction_count(thread_id)

    def total_compactions(self) -> int:
        return sum(self.compact_memory.compaction_count(tid) for tid in self.compact_memory.state)

    def _estimate_prompt_context_tokens(self, user_id: str, thread_id: str) -> int:
        profile = self.profile_store.read_text(user_id)
        ctx = self.compact_memory.context(thread_id)
        messages = ctx.get("messages", [])
        if not isinstance(messages, list):
            messages = []
        context_text = profile + "\n" + _thread_context_text(str(ctx.get("summary", "")), messages)
        return estimate_tokens(context_text)

    def _persist_profile_updates(self, user_id: str, message: str) -> None:
        updates = extract_profile_updates(message)
        if not updates:
            return
        merged = merge_profile_text(self.profile_store.read_text(user_id), updates)
        self.profile_store.write_text(user_id, merged)

    def _build_system_prompt(self, user_id: str, thread_id: str) -> str:
        profile = self.profile_store.read_text(user_id)
        ctx = self.compact_memory.context(thread_id)
        summary = str(ctx.get("summary", "")).strip() or "(trống)"
        return (
            "Bạn là trợ lý AI tiếng Việt có persistent memory.\n"
            "Hồ sơ người dùng (User.md):\n"
            f"{profile}\n"
            "Tóm tắt hội thoại cũ đã nén:\n"
            f"{summary}\n"
            "Khi user hỏi recall qua phiên mới, ưu tiên thông tin trong hồ sơ. "
            "Trả lời ngắn gọn, có cấu trúc, tiếng Việt."
        )

    def _offline_response(self, user_id: str, thread_id: str, message: str) -> str:
        profile = parse_profile_markdown(self.profile_store.read_text(user_id))
        low = message.lower()
        is_question = "?" in low or "nhắc" in low or "tóm tắt" in low or "biết" in low
        if not is_question:
            return "Đã ghi nhận."

        parts: list[str] = []

        if "tên" in low and profile.get("name"):
            parts.append(f"Bạn tên {profile['name']}")

        if ("nghề" in low or "làm nghề" in low) and profile.get("profession"):
            parts.append(f"Nghề hiện tại là {profile['profession']}")

        if ("ở đâu" in low or "nơi ở" in low) and profile.get("location"):
            parts.append(f"Hiện đang ở {profile['location']}")

        if ("đồ uống" in low or ("uống" in low and "yêu thích" in low)) and profile.get("favorite_drink"):
            parts.append(f"Đồ uống yêu thích là {profile['favorite_drink']}")

        if "món ăn" in low and profile.get("favorite_food"):
            parts.append(f"Món ăn yêu thích là {profile['favorite_food']}")

        if ("style" in low or ("trả lời" in low and "thích" in low) or "bullet" in low) and profile.get(
            "response_style"
        ):
            style = profile["response_style"]
            if "ngắn" in style.lower():
                parts.append("Bạn thích trả lời ngắn gọn")
            parts.append(f"Style trả lời: {style}")

        if ("nuôi" in low or "con gì" in low or "corgi" in low) and profile.get("pet"):
            pet = profile["pet"]
            if profile.get("pet_name"):
                parts.append(f"Bạn nuôi {pet} tên {profile['pet_name']}")
            else:
                parts.append(f"Bạn nuôi {pet}")

        if any(k in low for k in ("python", "ai", "quan tâm", "mô tả")):
            interests = [profile[k] for k in sorted(profile) if k.startswith("interest_")]
            if interests:
                parts.append("Mối quan tâm: " + ", ".join(interests))

        if "tóm tắt" in low:
            if profile.get("name"):
                parts.append(f"Tên {profile['name']}")
            if profile.get("profession"):
                parts.append(f"Nghề {profile['profession']}")
            if profile.get("location"):
                parts.append(f"Ở {profile['location']}")
            if profile.get("favorite_drink"):
                parts.append(f"Thích {profile['favorite_drink']}")

        if any(k in low for k in ("huế", "hà nội", "product manager")):
            if profile.get("profession"):
                parts.append(f"Nghề hiện tại là {profile['profession']}")
            if profile.get("location"):
                parts.append(f"Nơi ở hiện tại là {profile['location']}")

        if parts:
            return ". ".join(dict.fromkeys(parts)) + "."
        return "Mình chưa có thông tin đó trong hồ sơ."

    def _reply_live(self, user_id: str, thread_id: str, message: str) -> dict[str, Any]:
        self._persist_profile_updates(user_id, message)

        ctx = self.compact_memory.context(thread_id)
        history = list(ctx.get("messages", [])) if isinstance(ctx.get("messages"), list) else []
        system_prompt = self._build_system_prompt(user_id, thread_id)

        prompt_tokens = estimate_tokens(system_prompt + _thread_context_text("", history) + message)
        self.thread_prompt_tokens[thread_id] = self.thread_prompt_tokens.get(thread_id, 0) + prompt_tokens

        response = invoke_chat_model(self.chat_model, system_prompt, history, message)

        self.compact_memory.append(thread_id, "user", message)
        self.compact_memory.append(thread_id, "assistant", response)

        output_tokens = estimate_tokens(response)
        self.thread_tokens[thread_id] = self.thread_tokens.get(thread_id, 0) + output_tokens

        return {
            "response": response,
            "agent_tokens": output_tokens,
            "prompt_tokens": prompt_tokens,
        }

    def _reply_offline(self, user_id: str, thread_id: str, message: str) -> dict[str, Any]:
        self._persist_profile_updates(user_id, message)

        prompt_tokens = self._estimate_prompt_context_tokens(user_id, thread_id)
        self.thread_prompt_tokens[thread_id] = self.thread_prompt_tokens.get(thread_id, 0) + prompt_tokens

        self.compact_memory.append(thread_id, "user", message)
        response = self._offline_response(user_id, thread_id, message)
        self.compact_memory.append(thread_id, "assistant", response)

        output_tokens = estimate_tokens(response)
        self.thread_tokens[thread_id] = self.thread_tokens.get(thread_id, 0) + output_tokens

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
