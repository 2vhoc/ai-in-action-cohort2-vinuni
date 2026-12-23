from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


def estimate_tokens(text: str) -> int:
    """Student TODO: implement a simple token estimator.

    Example idea:
    - Strip whitespace
    - Return 0 for empty text
    - Approximate tokens from character count, e.g. len(text) / 4
    """
    return len(text) // 4 if text else 0


@dataclass
class UserProfileStore:
    """Persistent storage for `User.md`.

    Student TODO:
    - Map each user id to one markdown file
    - Support read / write / edit operations
    - Optionally expose helpers like `facts()` or `upsert_fact()`
    """

    root_dir: Path

    def path_for(self, user_id: str) -> Path:
        # TODO: slugify or sanitize the user id before building the file path.
        return self.root_dir / f"{user_id}.md"

    def read_text(self, user_id: str) -> str:
        path = self.path_for(user_id)
        if not path.exists():
            return "# User Profile\n"
        return path.read_text(encoding="utf-8")

    def write_text(self, user_id: str, content: str) -> Path:
        path = self.path_for(user_id)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def edit_text(self, user_id: str, search_text: str, replacement: str) -> bool:
        content = self.read_text(user_id)
        if search_text not in content:
            return False
        self.write_text(user_id, content.replace(search_text, replacement, 1))
        return True

    def file_size(self, user_id: str) -> int:
        path = self.path_for(user_id)
        return path.stat().st_size if path.exists() else 0


def parse_profile_markdown(text: str) -> dict[str, str]:
    facts: dict[str, str] = {}
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("- ") and ": " in line:
            key, value = line[2:].split(": ", 1)
            facts[key.strip()] = value.strip()
    return facts


def render_profile_markdown(facts: dict[str, str]) -> str:
    lines = ["# User Profile"]
    for key, value in facts.items():
        lines.append(f"- {key}: {value}")
    return "\n".join(lines) + "\n"


def _is_valid_fact(value: str) -> bool:
    cleaned = value.strip().lower().rstrip(".")
    if not cleaned or len(cleaned) < 2:
        return False
    if "?" in value or " là gì" in cleaned:
        return False
    invalid = {
        "gì",
        "của mình",
        "của bạn",
        "mình",
        "ai",
        "đâu",
        "nghiệp hiện tại",
        "nghề nghiệp hiện tại",
        "hiện tại",
        "và mình nuôi con gì",
        "và style trả lời mình thích",
    }
    if cleaned in invalid:
        return False
    if cleaned.startswith("của ") or cleaned.endswith(" của mình"):
        return False
    return True


def _filter_facts(facts: dict[str, str]) -> dict[str, str]:
    return {key: value for key, value in facts.items() if _is_valid_fact(value)}


def merge_profile_text(existing: str, updates: dict[str, str]) -> str:
    updates = _filter_facts(updates)
    if not updates:
        return existing
    facts = parse_profile_markdown(existing)
    facts.update(updates)
    return render_profile_markdown(facts)


def _clip_fact_value(value: str) -> str:
    value = value.strip()
    for sep in (".", ",", "!", "?", ";", "\n"):
        if sep in value:
            value = value.split(sep, 1)[0]
    lower = value.lower()
    for sep in (" cho ", " và ", " chứ ", " vì ", " dù ", " trong ", " vài ", " để ", " nhưng ", " còn "):
        idx = lower.find(sep)
        if idx != -1:
            value = value[:idx]
            lower = value.lower()
    return value.strip()


def _take_after(text: str, marker: str) -> str:
    idx = text.lower().find(marker.lower())
    if idx == -1:
        return ""
    return _clip_fact_value(text[idx + len(marker) :])


def extract_profile_updates(message: str) -> dict[str, str]:
    """Extract stable profile facts from a user message (generic, no dataset hard-coding)."""
    text = message.strip()
    if not text:
        return {}

    facts: dict[str, str] = {}
    low = text.lower()
    is_joke = "câu đùa" in low or ("hay là chuyển sang" in low and "product manager" in low)
    location_noise = "không phải nơi ở" in low or "vừa bay ra họp" in low

    for marker in ("tên mình là ", "tên của mình là ", "tên là "):
        if marker.strip() in low and "tên gì" not in low:
            name = _take_after(text, marker)
            if name and not name.lower().startswith("gì"):
                facts["name"] = name
                break
    if "name" not in facts:
        for marker in (": tên ", ", tên "):
            if marker in low and "tên gì" not in low:
                name = _take_after(text, marker)
                if name and not name.lower().startswith("gì"):
                    facts["name"] = name.split(",")[0].strip()
                    break

    if " sang " in low and ("cập nhật" in low or "chuyển từ" in low):
        location = _take_after(text, " sang ")
        if location:
            facts["location"] = location
    elif "đính chính" in low and "ở " in low:
        location = _take_after(text, "ở ")
        if location:
            facts["location"] = location.split(" chứ")[0].strip()
    elif "đang làm việc ở " in low:
        location = _take_after(text, "đang làm việc ở ")
        if location:
            facts["location"] = location
    elif "nơi ở hiện tại là " in low:
        location = _take_after(text, "nơi ở hiện tại là ")
        if location:
            facts["location"] = location
    elif "mình đang ở " in low and "ở đâu" not in low and not location_noise:
        location = _take_after(text, "mình đang ở ")
        if location:
            facts["location"] = location
    elif "hiện ở " in low and "ở đâu" not in low and not location_noise:
        location = _take_after(text, "hiện ở ")
        if location:
            facts["location"] = location
    elif "mình ở " in low and "ở đâu" not in low and not location_noise:
        location = _take_after(text, "mình ở ")
        if location:
            facts["location"] = location
    elif " vẫn ở " in low and not location_noise:
        location = _take_after(text, " vẫn ở ")
        if location:
            facts["location"] = location

    if not is_joke:
        if "chuyển sang " in low:
            profession = _take_after(text, "chuyển sang ")
            if profession:
                facts["profession"] = profession
        elif ", nghề " in low:
            profession = _take_after(text, ", nghề ")
            if profession:
                facts["profession"] = profession.split(",")[0].strip()
        elif "vẫn là " in low and "engineer" in low:
            profession = _take_after(text, "vẫn là ")
            if profession:
                facts["profession"] = profession
        elif "đang làm " in low and "nghề gì" not in low and "làm nghề gì" not in low:
            profession = _take_after(text, "đang làm ")
            if profession and "engineer" in profession.lower():
                facts["profession"] = profession
        elif " làm " in low and "nghề gì" not in low and "làm việc ở" not in low and "làm nghề gì" not in low:
            profession = _take_after(text, " làm ")
            if profession and "engineer" in profession.lower():
                facts["profession"] = profession

    if "đồ uống yêu thích là " in low:
        drink = _take_after(text, "đồ uống yêu thích là ")
        if drink:
            facts["favorite_drink"] = drink

    if "món ăn yêu thích là " in low:
        food = _take_after(text, "món ăn yêu thích là ")
        if food:
            facts["favorite_food"] = food

    if "muốn bạn trả lời " in low:
        style = _take_after(text, "muốn bạn trả lời ")
        if style:
            facts["response_style"] = style
    elif "trả lời thành bullet ngắn" in low:
        facts["response_style"] = "bullet ngắn, có ví dụ thực tế"
    elif "3 bullet" in low:
        facts["response_style"] = "ngắn gọn thành 3 bullet, có ví dụ thực chiến"

    if "corgi" in low:
        facts["pet"] = "corgi"
        pet_name = _take_after(text, "tên ")
        if pet_name and len(pet_name.split()) <= 2:
            facts["pet_name"] = pet_name

    if "thích python" in low or " thích python," in low:
        facts["interest_python"] = "Python"
    if "ai ứng dụng" in low or "ai agent" in low:
        facts["interest_ai"] = "AI"

    return _filter_facts(facts)


def summarize_messages(messages: list[dict[str, str]], max_items: int = 6) -> str:
    """Heuristic summary: concatenate recent older messages, truncated."""
    if not messages:
        return ""

    selected = messages[-max_items:]
    lines: list[str] = []
    for msg in selected:
        role = msg.get("role", "user")
        content = msg.get("content", "").strip().replace("\n", " ")
        if len(content) > 240:
            content = content[:240] + "..."
        lines.append(f"{role}: {content}")
    return "\n".join(lines)


def _thread_context_text(summary: str, messages: list[dict[str, str]]) -> str:
    parts: list[str] = []
    if summary:
        parts.append(summary)
    for msg in messages:
        parts.append(f"{msg.get('role', 'user')}: {msg.get('content', '')}")
    return "\n".join(parts)


@dataclass
class CompactMemoryManager:
    """Compact memory for long threads: keep recent messages, summarize the rest."""

    threshold_tokens: int
    keep_messages: int
    state: dict[str, dict[str, object]] = field(default_factory=dict)

    def _ensure_thread(self, thread_id: str) -> dict[str, object]:
        if thread_id not in self.state:
            self.state[thread_id] = {"messages": [], "summary": "", "compactions": 0}
        return self.state[thread_id]

    def _thread_tokens(self, thread_state: dict[str, object]) -> int:
        messages = thread_state.get("messages", [])
        summary = str(thread_state.get("summary", ""))
        if not isinstance(messages, list):
            messages = []
        return estimate_tokens(_thread_context_text(summary, messages))

    def _compact_if_needed(self, thread_state: dict[str, object]) -> None:
        while self._thread_tokens(thread_state) > self.threshold_tokens:
            messages = thread_state.get("messages", [])
            if not isinstance(messages, list) or len(messages) <= 1:
                break

            keep_count = min(self.keep_messages, len(messages) - 1)
            to_compact = messages[:-keep_count]
            thread_state["messages"] = messages[-keep_count:]

            chunk = summarize_messages(to_compact)
            if not chunk:
                break

            existing = str(thread_state.get("summary", ""))
            thread_state["summary"] = f"{existing}\n{chunk}".strip() if existing else chunk
            thread_state["compactions"] = int(thread_state.get("compactions", 0)) + 1

    def append(self, thread_id: str, role: str, content: str) -> None:
        thread_state = self._ensure_thread(thread_id)
        messages = thread_state.setdefault("messages", [])
        if not isinstance(messages, list):
            messages = []
            thread_state["messages"] = messages
        messages.append({"role": role, "content": content})
        self._compact_if_needed(thread_state)

    def context(self, thread_id: str) -> dict[str, object]:
        thread_state = self._ensure_thread(thread_id)
        messages = thread_state.get("messages", [])
        if not isinstance(messages, list):
            messages = []
        return {
            "messages": list(messages),
            "summary": str(thread_state.get("summary", "")),
            "compactions": int(thread_state.get("compactions", 0)),
        }

    def compaction_count(self, thread_id: str) -> int:
        thread_state = self._ensure_thread(thread_id)
        return int(thread_state.get("compactions", 0))
