import os
import sys
from dotenv import load_dotenv

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.core.gemini_provider import GeminiProvider

def main():
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ Lỗi: Vui lòng thiết lập GEMINI_API_KEY trong file .env")
        return

    try:
        provider = GeminiProvider(api_key=api_key)
        
        prompt = "Tôi muốn mua 2 áo thun ship về Hà Nội. Shop còn hàng không và tổng chi phí hết bao nhiêu?"
        print(f"--- Hiệp 1: Chatbot Baseline (Không dùng Agent) ---")
        print(f"Khách hàng: {prompt}")
        print("\nChatbot: ", end="", flush=True)
        
        for chunk in provider.stream(prompt):
            print(chunk, end="", flush=True)
        print("\n\n✅ Đã chạy xong Baseline. Bạn sẽ thấy Chatbot tự bịa (hallucinate) thông tin về giá, số lượng kho và phí ship.")
        
    except Exception as e:
        print(f"\n❌ Lỗi trong quá trình chạy: {e}")

if __name__ == "__main__":
    main()
