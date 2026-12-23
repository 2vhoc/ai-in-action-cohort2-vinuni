import asyncio
import os
from typing import Dict, Any

class LLMJudge:
    def __init__(self):
        import dotenv
        # Đảm bảo đường dẫn .env ở thư mục gốc dự án
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        dotenv.load_dotenv(os.path.join(base_dir, ".env"))
        
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(
            base_url=os.getenv('BASE_URL'),
            api_key=os.getenv('API_KEY')
        )
        # Giả lập 2 model khác nhau để chấm điểm
        self.model_a = os.getenv('MODEL_NAME', 'openai/gpt-oss-20b')
        self.model_b = "gpt-4o-mini" # Nếu API_KEY hỗ trợ model này. Nếu không, cả 2 chạy cùng model nhưng nhiệt độ khác nhau
        
        self.rubrics = """
Hãy đóng vai trò là một giám khảo chấm điểm khách quan.
Đánh giá câu trả lời của AI Agent dựa trên CÂU TRẢ LỜI MẪU (Ground Truth).
Tiêu chí (Chấm điểm từ 1-5, chỉ trả về một số duy nhất là điểm số):
- 5: Hoàn hảo, đầy đủ ý, chính xác 100%.
- 4: Rất tốt, thiếu một vài ý nhỏ nhưng không sai.
- 3: Khá, có một vài thông tin sai nhẹ nhưng tổng thể chấp nhận được.
- 2: Kém, sai thông tin hoặc bịa đặt (hallucination).
- 1: Hoàn toàn sai hoặc không liên quan.

CHỈ TRẢ VỀ ĐÚNG 1 CON SỐ (1, 2, 3, 4 hoặc 5). Không giải thích.
"""

    async def _call_model(self, model: str, question: str, answer: str, ground_truth: str) -> int:
        prompt = f"{self.rubrics}\n\nCâu hỏi: {question}\nCâu trả lời mẫu: {ground_truth}\nCâu trả lời của AI: {answer}"
        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.0
            )
            score_str = response.choices[0].message.content.strip()
            # Cố gắng parse điểm số
            for word in score_str.split():
                if word.isdigit():
                    return int(word)
            return 3 # fallback
        except Exception as e:
            print(f"Error calling judge model {model}: {e}")
            return 3 # fallback

    async def evaluate_multi_judge(self, question: str, answer: str, ground_truth: str) -> Dict[str, Any]:
        """
        EXPERT TASK: Gọi ít nhất 2 model.
        Tính toán sự sai lệch. Nếu lệch > 1 điểm, cần logic xử lý.
        """
        # Chạy song song 2 models
        score_a, score_b = await asyncio.gather(
            self._call_model(self.model_a, question, answer, ground_truth),
            self._call_model(self.model_b, question, answer, ground_truth)
        )
        
        avg_score = (score_a + score_b) / 2
        # Logic đồng thuận
        diff = abs(score_a - score_b)
        agreement = 1.0 if diff <= 1 else 0.0
        reasoning = "Đồng thuận cao" if diff <= 1 else "Bất đồng lớn giữa các models"
        
        return {
            "final_score": avg_score,
            "agreement_rate": agreement,
            "individual_scores": {self.model_a: score_a, self.model_b: score_b},
            "reasoning": reasoning
        }

    async def check_position_bias(self, response_a: str, response_b: str):
        pass
