from __future__ import annotations

from pathlib import Path

from agent_advanced import AdvancedAgent
from agent_baseline import BaselineAgent
from config import LabConfig, load_config
from memory_store import CompactMemoryManager, UserProfileStore


def make_config(tmp_path: Path) -> LabConfig:
    base = load_config()
    return LabConfig(
        base_dir=tmp_path,
        data_dir=base.data_dir,
        state_dir=tmp_path / "state",
        compact_threshold_tokens=120,
        compact_keep_messages=2,
        model=base.model,
        judge_model=base.judge_model,
    )


def test_user_markdown_read_write_edit(tmp_path: Path) -> None:
    store = UserProfileStore(tmp_path / "profiles")
    user_id = "test-user"

    store.write_text(user_id, "# User Profile\n- name: Alice\n")
    assert "Alice" in store.read_text(user_id)

    store.write_text(user_id, "# User Profile\n- name: Alice\n- location: Hue\n")
    assert "Hue" in store.read_text(user_id)

    assert store.edit_text(user_id, "Hue", "Da Nang") is True
    content = store.read_text(user_id)
    assert "Da Nang" in content
    assert "Hue" not in content
    assert store.file_size(user_id) > 0


def test_compact_trigger(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    mgr = CompactMemoryManager(
        threshold_tokens=config.compact_threshold_tokens,
        keep_messages=config.compact_keep_messages,
    )

    for i in range(8):
        mgr.append("thread-a", "user", f"message {i} " + ("x" * 80))

    assert mgr.compaction_count("thread-a") > 0
    ctx = mgr.context("thread-a")
    assert len(ctx["messages"]) <= config.compact_keep_messages
    assert ctx["summary"]


def test_cross_session_recall(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    baseline = BaselineAgent(config, force_offline=True)
    advanced = AdvancedAgent(config, force_offline=True)
    user_id = "recall-user"

    baseline.reply(user_id, "session-1", "Chào bạn, mình tên là TestUser.")
    advanced.reply(user_id, "session-1", "Chào bạn, mình tên là TestUser.")

    baseline_answer = baseline.reply(user_id, "session-2", "Mình tên gì?")["response"]
    advanced_answer = advanced.reply(user_id, "session-2", "Mình tên gì?")["response"]

    assert "TestUser" not in baseline_answer
    assert "TestUser" in advanced_answer


def test_compact_reduces_prompt_load_on_long_thread(tmp_path: Path) -> None:
    config = make_config(tmp_path)
    baseline = BaselineAgent(config, force_offline=True)
    advanced = AdvancedAgent(config, force_offline=True)
    user_id = "long-thread-user"
    thread_id = "long-thread"

    for i in range(12):
        message = f"Turn {i}: " + ("benchmark context " * 20)
        baseline.reply(user_id, thread_id, message)
        advanced.reply(user_id, thread_id, message)

    baseline_prompt = baseline.prompt_token_usage(thread_id)
    advanced_prompt = advanced.prompt_token_usage(thread_id)

    assert advanced.compaction_count(thread_id) > 0
    assert advanced_prompt < baseline_prompt
