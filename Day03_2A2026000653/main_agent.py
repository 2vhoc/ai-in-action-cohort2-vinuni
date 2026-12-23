import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.gemini_provider import GeminiProvider
from src.agent.agent import ReActAgent
from src.tools.retail_tools import retail_tools_config

def main():
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Lỗi: Vui lòng thiết lập GEMINI_API_KEY trong file .env")
        return

    try:
        # Initialize LLM Provider
        llm = GeminiProvider(api_key=api_key)
        
        # Initialize Agent
        agent = ReActAgent(llm=llm, tools=retail_tools_config, max_steps=5)
        
        prompt = "Tôi muốn mua 2 áo thun ship về Hà Nội. Shop còn hàng không và tổng chi phí hết bao nhiêu?"
        print(f"--- Hiệp 2 & 3: ReAct Agent (Có suy luận & Dùng công cụ) ---")
        print(f"Khách hàng: {prompt}")
        
        print("\n▶️ BẮT ĐẦU VÒNG LẶP SUY LUẬN:")
        final_answer = agent.run(prompt)
        
        print(f"\n==============================================")
        print(f"✅ KẾT QUẢ CUỐI CÙNG (FINAL ANSWER):")
        print(final_answer)
        print(f"==============================================")
        
    except Exception as e:
        print(f"\n❌ Lỗi trong quá trình chạy: {e}")

if __name__ == "__main__":
    main()
