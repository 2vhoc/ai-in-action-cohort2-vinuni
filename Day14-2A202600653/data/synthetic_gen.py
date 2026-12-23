from asyncio import base_events
from openai import api_key
import json
import asyncio
import os
from typing import List, Dict

# Giả lập việc gọi LLM để tạo dữ liệu (Students will implement this)
async def generate_qa_from_text(text: str, num_pairs: int = 5) -> List[Dict]:
    """
    TODO: Sử dụng OpenAI/Anthropic API để tạo các cặp (Question, Expected Answer, Context)
    từ đoạn văn bản cho trước.
    Yêu cầu: Tạo ít nhất 1 câu hỏi 'lừa' (adversarial) hoặc cực khó.
    """
    print(f"Generating {num_pairs} QA pairs from text...")
    import dotenv
    dotenv.load_dotenv()
    MODEL = os.getenv('MODEL_NAME', 'openai/gpt-oss-20b')
    from openai import AsyncOpenAI
    client = AsyncOpenAI(
        base_url=os.getenv('BASE_URL'),
        api_key=os.getenv('API_KEY'),
    )
    
    user_prompt = """
    Dưới đây là một đoạn văn bản. Hãy đọc kỹ nội dung và tạo ra các cặp Question-Answer chất lượng cao phục vụ cho bài toán Question Answering.

Yêu cầu:
* Chỉ sử dụng thông tin xuất hiện trong đoạn văn bản.
* Câu hỏi phải rõ ràng, tự nhiên và có thể trả lời trực tiếp từ nội dung.
* Sinh đa dạng các loại câu hỏi (factoid, định nghĩa, nguyên nhân, so sánh, số liệu, quy trình nếu có).
* YÊU CẦU ĐẶC BIỆT: Tạo ít nhất 1 câu hỏi 'lừa' (adversarial) hoặc cực khó.
* Câu trả lời phải ngắn gọn, chính xác và đầy đủ.
* Gán độ khó cho mỗi câu hỏi: easy, medium hoặc hard.
* Trả về duy nhất một đối tượng JSON hợp lệ, không kèm giải thích, markdown hay văn bản bổ sung.

Số lượng câu hỏi cần tạo: {num_pairs}

Đoạn văn bản:
{text}

Schema JSON bắt buộc:
{{
  "data": [
    {{
      "question": "string",
      "expected_answer": "string",
      "context": "string",
      "metadata": {{
        "difficulty": "easy|medium|hard",
        "type": "string"
      }}
    }}
  ]
}}

Chỉ trả về JSON hợp lệ.
"""
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Bạn là một chuyên gia tạo dữ liệu đánh giá (Evaluation Dataset). Bạn chỉ trả về JSON hợp lệ, không nói thêm gì khác."},
                {"role": "user", "content": user_prompt.format(num_pairs=num_pairs, text=text)},
            ],
            response_format={ "type": "json_object" }
        )
        
        content = response.choices[0].message.content
        data = json.loads(content)
        return data.get("data", [])
        
    except Exception as e:
        print(f"Lỗi khi gọi API: {e}")
        return []

async def main():
    import os
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files_to_read = [
        "README.md",
        "GRADING_RUBRIC.md",
        "data/HARD_CASES_GUIDE.md"
    ]
    
    all_qa_pairs = []
    
    for filename in files_to_read:
        file_path = os.path.join(base_dir, filename)
        if os.path.exists(file_path):
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            print(f"Reading {filename}...")
            # Xin 20 câu hỏi mỗi file để đảm bảo trên 50 test cases
            qa_pairs = await generate_qa_from_text(content, 20)
            
            # Gắn context ground truth id để phục vụ Eval Hit Rate
            for qa in qa_pairs:
                if 'metadata' not in qa:
                    qa['metadata'] = {}
                qa['metadata']['ground_truth_id'] = filename
                
            all_qa_pairs.extend(qa_pairs)
        else:
            print(f"File not found: {file_path}")
    
    current_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(current_dir, "golden_set.jsonl")
    
    with open(output_path, "w", encoding="utf-8") as f:
        for pair in all_qa_pairs:
            f.write(json.dumps(pair, ensure_ascii=False) + "\n")
    print(f"Done! Generated {len(all_qa_pairs)} test cases and saved to {output_path}")

if __name__ == "__main__":
    asyncio.run(main())
