import os
import re
import json
from typing import List, Dict, Any, Optional
from src.core.llm_provider import LLMProvider
from src.telemetry.logger import logger

class ReActAgent:
    """
    A ReAct-style Agent that follows the Thought-Action-Observation loop.
    """
    
    def __init__(self, llm: LLMProvider, tools: List[Dict[str, Any]], max_steps: int = 5):
        self.llm = llm
        self.tools = tools
        self.max_steps = max_steps
        self.history = []

    def get_system_prompt(self) -> str:
        """
        System prompt that instructs the agent to follow ReAct.
        """
        tool_descriptions = "\n".join([f"- {t['name']}: {t['description']}" for t in self.tools])
        return f"""
You are an intelligent retail assistant. You must use the Thought-Action-Observation loop to solve tasks.
You have access to the following tools:
{tool_descriptions}

Use the EXACT following format for your responses:
Thought: your reasoning about what to do next.
Action: tool_name({{"arg_name": "arg_value"}})
Observation: the result of the action (provided by the system, you do not write this).

If you have enough information to answer the user's request, use this format:
Thought: I know the final answer.
Final Answer: your final response to the user.

IMPORTANT: 
- Always provide valid JSON inside the Action's parentheses. 
- Do NOT add markdown code blocks like ```json around the arguments.
- Only output ONE Thought and ONE Action at a time, then stop and wait for Observation.
- When calling calculate_shipping, ensure weight_kg is a float number.
"""

    def run(self, user_input: str) -> str:
        """
        ReAct loop logic.
        """
        logger.log_event("AGENT_START", {"input": user_input, "model": self.llm.model_name})
        
        current_prompt = user_input
        steps = 0

        while steps < self.max_steps:
            steps += 1
            print(f"\n🔄 [Bước {steps}/{self.max_steps}] LLM đang suy nghĩ...")
            
            # Generate LLM response
            result = self.llm.generate(current_prompt, system_prompt=self.get_system_prompt())
            content = result.get("content", "")
            
            print(f"\n--- 🧠 LLM RAW OUTPUT --- \n{content.strip()}\n-------------------------")
            
            # Parse Final Answer
            final_answer_match = re.search(r'Final Answer:\s*(.*)', content, re.DOTALL | re.IGNORECASE)
            if final_answer_match:
                logger.log_event("AGENT_END", {"steps": steps, "status": "success"})
                return final_answer_match.group(1).strip()
            
            # Parse Action
            action_match = re.search(r'Action:\s*([a-zA-Z0-9_]+)\((.*?)\)', content, re.DOTALL)
            if action_match:
                tool_name = action_match.group(1).strip()
                args_str = action_match.group(2).strip()
                
                print(f"\n🛠️  AGENT GỌI TOOL: {tool_name}")
                print(f"📦 Tham số (Args) : {args_str}")
                
                # Execute tool
                observation = self._execute_tool(tool_name, args_str)
                print(f"👀 KẾT QUẢ TRẢ VỀ TỪ TOOL (Observation): {observation}")
                
                # Append to prompt
                current_prompt += f"\n\n{content}\nObservation: {observation}\n"
                
                logger.log_event("TOOL_CALL", {"tool": tool_name, "args": args_str, "observation": observation})
            else:
                # If no Action and no Final Answer
                print("\n⚠️ LLM trả về sai định dạng Action/Final Answer.")
                current_prompt += f"\n\n{content}\nObservation: Error: Invalid format. Please provide Action: tool_name({{\"key\": \"val\"}}) or Final Answer: your answer.\n"
            
        logger.log_event("AGENT_END", {"steps": steps, "status": "timeout"})
        return "Xin lỗi, tôi đã mất quá nhiều thời gian suy nghĩ nhưng chưa tìm ra câu trả lời cuối cùng."

    def _execute_tool(self, tool_name: str, args_str: str) -> str:
        """
        Execute tools dynamically based on name and json arguments.
        """
        from src.tools.retail_tools import check_inventory, get_item_price, calculate_shipping
        
        # Try to parse arguments, handle potential LLM quirks
        try:
            # Clean up markdown formatting if LLM incorrectly added it
            if args_str.startswith("```json"):
                args_str = args_str.replace("```json", "").replace("```", "").strip()
                
            args = json.loads(args_str)
        except json.JSONDecodeError:
            return "Error: arguments are not valid JSON. Make sure you use double quotes."
            
        try:
            if tool_name == "check_inventory":
                return check_inventory(args.get("item_name", ""))
            elif tool_name == "get_item_price":
                return get_item_price(args.get("item_name", ""))
            elif tool_name == "calculate_shipping":
                weight = float(args.get("weight_kg", 0.0))
                return calculate_shipping(args.get("city", ""), weight)
            else:
                return f"Error: Tool '{tool_name}' not found."
        except Exception as e:
            return f"Error executing tool '{tool_name}': {str(e)}"
