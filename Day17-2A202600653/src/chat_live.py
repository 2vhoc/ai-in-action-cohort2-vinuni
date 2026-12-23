#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from agent_advanced import AdvancedAgent
from agent_baseline import BaselineAgent
from config import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat live with Groq-backed agents")
    parser.add_argument("--agent", choices=["baseline", "advanced"], default="advanced")
    parser.add_argument("--user-id", default="live-user")
    parser.add_argument("--thread-id", default="live-thread")
    args = parser.parse_args()

    config = load_config(Path(__file__).resolve().parent.parent)
    agent = AdvancedAgent(config, force_offline=False) if args.agent == "advanced" else BaselineAgent(config, force_offline=False)

    if getattr(agent, "chat_model", None) is None:
        raise SystemExit("Không kết nối được Groq. Kiểm tra GROQ_API_KEY trong .env")

    print(f"Live chat ({args.agent}) — Groq model: {config.model.model_name}")
    print("Gõ 'exit' để thoát.\n")

    while True:
        try:
            message = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not message:
            continue
        if message.lower() in {"exit", "quit", "q"}:
            break

        result = agent.reply(args.user_id, args.thread_id, message)
        print(f"Agent: {result['response']}\n")


if __name__ == "__main__":
    main()
