import asyncio
import os
import json
from typing import List, Dict

class MainAgent:
    def __init__(self, version: str = "Agent_V2_Optimized"):
        self.version = version
        self.base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.documents = {
            "README.md": self._load_file("README.md"),
            "GRADING_RUBRIC.md": self._load_file("GRADING_RUBRIC.md"),
            "data/HARD_CASES_GUIDE.md": self._load_file("data/HARD_CASES_GUIDE.md")
        }
        import dotenv
        dotenv.load_dotenv(os.path.join(self.base_dir, ".env"))
        from openai import AsyncOpenAI
        self.client = AsyncOpenAI(
            base_url=os.getenv('BASE_URL'),
            api_key=os.getenv('API_KEY')
        )
        self.model = os.getenv('MODEL_NAME', 'openai/gpt-oss-20b')

    def _load_file(self, filename: str) -> str:
        path = os.path.join(self.base_dir, filename)
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return f.read()
        return ""

    def _retrieve(self, question: str) -> List[str]:
        # Giả lập V1: Tìm kiếm ngẫu nhiên/cứng nhắc dẫn đến sai lệch
        if self.version == "Agent_V1_Base":
            return ["README.md"] # Luôn trả về README.md cho bản V1 (mô phỏng Hit Rate thấp)
            
        # Bản V2: Tìm kiếm keyword cơ bản (Simple BM25 mockup)
        q_words = set(question.lower().split())
        scores = []
        for filename, content in self.documents.items():
            content_lower = content.lower()
            score = sum(1 for w in q_words if w in content_lower)
            scores.append((score, filename))
        
        scores.sort(reverse=True, key=lambda x: x[0])
        # Trả về top 1 hoặc top 2 document ID
        return [s[1] for s in scores[:2] if s[0] > 0] or ["README.md"]

    async def query(self, question: str) -> Dict:
        retrieved_ids = self._retrieve(question)
        contexts_content = "\n\n".join([f"[{doc_id}]: {self.documents[doc_id]}" for doc_id in retrieved_ids])
        
        prompt = f"Bạn là Agent hỗ trợ. Hãy trả lời câu hỏi dựa trên tài liệu sau.\n\nTài liệu:\n{contexts_content}\n\nCâu hỏi: {question}"
        
        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            answer = response.choices[0].message.content
            tokens = response.usage.total_tokens if response.usage else 0
        except Exception as e:
            answer = f"Error: {e}"
            tokens = 0
            
        return {
            "answer": answer,
            "contexts": retrieved_ids, # Trả về list document IDs để tính Hit Rate
            "metadata": {
                "model": self.model,
                "tokens_used": tokens,
                "sources": retrieved_ids
            }
        }

if __name__ == "__main__":
    agent = MainAgent()
    async def test():
        resp = await agent.query("Tại sao AI Evaluation lại quan trọng?")
        print(resp)
    asyncio.run(test())
