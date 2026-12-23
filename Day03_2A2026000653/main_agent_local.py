import os
import sys

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.local_provider import LocalProvider
from src.agent.agent import ReActAgent
from src.tools.retail_tools import retail_tools_config

def main():
    model_path = "/home/vuvanhoc/Study/Applied_AI_Talent/3_Day/models/Phi-3-mini-4k-instruct-q4.gguf"
    
    if not os.path.exists(model_path):
        print(f"❌ Lỗi: Không tìm thấy model tại {model_path}")
        return

    try:
        print("Đang tải Local Provider...")
        # Initialize LLM Provider
        llm = LocalProvider(model_path=model_path)
        
        # Initialize Agent
        agent = ReActAgent(llm=llm, tools=retail_tools_config, max_steps=5)
        
        prompt = "Tôi muốn mua 2 áo thun ship về Hà Nội. Shop còn hàng không và tổng chi phí hết bao nhiêu?"
        print(f"--- Hiệp 2 & 3: ReAct Agent (Local Model) ---")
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
