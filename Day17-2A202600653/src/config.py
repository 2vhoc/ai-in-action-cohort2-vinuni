from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import os

from dotenv import load_dotenv

from model_provider import ProviderConfig, normalize_provider

@dataclass
class LabConfig:
    """Student TODO: define the shared configuration for the lab.

    Hints:
    - Keep paths for the repo root, dataset directory, and state directory.
    - Add compact-memory settings such as threshold and number of messages to keep.
    - Add provider settings for `openai`, `custom`, `gemini`, `anthropic`, `ollama`, and `openrouter`.
    """

    base_dir: Path
    data_dir: Path
    state_dir: Path
    compact_threshold_tokens: int
    compact_keep_messages: int
    model: ProviderConfig
    judge_model: ProviderConfig


def _build_provider_config(provider: str, model_name: str, temperature: float) -> ProviderConfig:
    provider = normalize_provider(provider)

    if provider == "groq":
        return ProviderConfig(
            provider="groq",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("GROQ_API_KEY"),
            base_url=os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1"),
        )

    if provider == "openai":
        return ProviderConfig(
            provider="openai",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY"),
        )

    if provider == "custom":
        return ProviderConfig(
            provider="custom",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("CUSTOM_API_KEY") or os.getenv("OPENAI_API_KEY"),
            base_url=os.getenv("CUSTOM_BASE_URL"),
        )

    if provider == "gemini":
        return ProviderConfig(
            provider="gemini",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY"),
        )

    if provider == "anthropic":
        return ProviderConfig(
            provider="anthropic",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("ANTHROPIC_API_KEY"),
        )

    if provider == "ollama":
        return ProviderConfig(
            provider="ollama",
            model_name=model_name,
            temperature=temperature,
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        )

    if provider == "openrouter":
        return ProviderConfig(
            provider="openrouter",
            model_name=model_name,
            temperature=temperature,
            api_key=os.getenv("OPENROUTER_API_KEY"),
        )

    return ProviderConfig(
        provider=provider,
        model_name=model_name,
        temperature=temperature,
        api_key=os.getenv("OPENAI_API_KEY"),
    )


def load_config(base_dir: Path | None = None) -> LabConfig:
    """Student TODO: load environment variables and return a LabConfig.

    Pseudocode:
    1. Resolve the repo root or default to the current file parent.
    2. Optionally load values from `.env`.
    3. Create `state/` if it does not exist.
    4. Return a populated LabConfig instance.
    """

    root = (base_dir or Path(__file__).resolve().parent.parent).resolve()
    load_dotenv(root / ".env")

    data_dir = root / "data"
    state_dir = root / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / "profiles").mkdir(parents=True, exist_ok=True)

    compact_threshold_tokens = int(os.getenv("COMPACT_THRESHOLD_TOKENS", "800"))
    compact_keep_messages = int(os.getenv("COMPACT_KEEP_MESSAGES", "10"))

    provider = os.getenv("LLM_PROVIDER", "openai")
    model_name = os.getenv("LLM_MODEL", "gpt-4o-mini")
    judge_provider = os.getenv("JUDGE_PROVIDER", provider)
    judge_model_name = os.getenv("JUDGE_MODEL", model_name)

    model = _build_provider_config(provider, model_name, float(os.getenv("LLM_TEMPERATURE", "0.0")))
    judge_model = _build_provider_config(
        judge_provider,
        judge_model_name,
        float(os.getenv("JUDGE_TEMPERATURE", "0.0")),
    )
    return LabConfig(
        base_dir=root,
        data_dir=data_dir,
        state_dir=state_dir,
        compact_threshold_tokens=compact_threshold_tokens,
        compact_keep_messages=compact_keep_messages,
        model=model,
        judge_model=judge_model,
    )
