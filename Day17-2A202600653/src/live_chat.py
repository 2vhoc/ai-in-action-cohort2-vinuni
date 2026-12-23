from __future__ import annotations

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage


def invoke_chat_model(model, system_prompt: str, history: list[dict[str, str]], user_message: str) -> str:
    messages: list = [SystemMessage(content=system_prompt)]
    for item in history:
        if item["role"] == "user":
            messages.append(HumanMessage(content=item["content"]))
        else:
            messages.append(AIMessage(content=item["content"]))
    messages.append(HumanMessage(content=user_message))
    result = model.invoke(messages)
    content = getattr(result, "content", str(result))
    if isinstance(content, list):
        parts: list[str] = []
        for block in content:
            if isinstance(block, dict) and block.get("type") == "text":
                parts.append(str(block.get("text", "")))
            else:
                parts.append(str(block))
        return "".join(parts).strip()
    return str(content).strip()
