# Day03_2A2026000653
# Bài Thực Hành 3: Chatbot vs Agent ReAct (Phiên bản Công nghiệp)

Chào mừng bạn đến với Giai đoạn 3 của khóa học AI Agentic! Bài thực hành này tập trung vào việc chuyển từ một Chatbot LLM đơn giản sang một **Agent ReAct** tinh vi với khả năng giám sát theo tiêu chuẩn công nghiệp.

## 🚀 Bắt Đầu

### 1. Cài Đặt Môi Trường
Sao chép `.env.example` thành `.env` và điền các khóa API (API keys) của bạn:
```bash
cp .env.example .env
```

### 2. Cài Đặt Các Phụ Thuộc (Dependencies)
```bash
pip install -r requirements.txt
```

### 3. Cấu Trúc Thư Mục
- `src/tools/`: Điểm mở rộng cho các công cụ tùy chỉnh của bạn.

## 🏠 Chạy Các Mô Hình Cục Bộ (CPU)

Nếu bạn không muốn sử dụng OpenAI hoặc Gemini, bạn có thể chạy các mô hình mã nguồn mở (như Phi-3) trực tiếp trên CPU của mình bằng cách sử dụng `llama-cpp-python`.

### 1. Tải Xuống Mô Hình
Tải xuống **Phi-3-mini-4k-instruct-q4.gguf** (khoảng 2.2GB) từ Hugging Face:
- [Phi-3-mini-4k-instruct-GGUF](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf)
- Tải trực tiếp: [phi-3-mini-4k-instruct-q4.gguf](https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf/resolve/main/Phi-3-mini-4k-instruct-q4.gguf)

### 2. Đặt Mô Hình Vào Dự Án
Tạo một thư mục `models/` trong thư mục gốc và di chuyển tệp `.gguf` đã tải xuống vào đó.

### 3. Cập Nhật `.env`
Thay đổi `DEFAULT_PROVIDER` của bạn và thiết lập đường dẫn:
```env
DEFAULT_PROVIDER=local
LOCAL_MODEL_PATH=./models/Phi-3-mini-4k-instruct-q4.gguf
```

## 🎯 Mục Tiêu Bài Thực Hành

1.  **Chatbot Cơ Bản (Baseline)**: Quan sát những hạn chế của một LLM tiêu chuẩn khi đối mặt với suy luận gồm nhiều bước.
2.  **Vòng lặp ReAct**: Triển khai chu kỳ `Suy nghĩ-Hành động-Quan sát` (Thought-Action-Observation) trong `src/agent/agent.py`.
3.  **Chuyển Đổi Nhà Cung Cấp**: Chuyển đổi qua lại giữa OpenAI và Gemini một cách liền mạch bằng giao diện `LLMProvider`.
4.  **Phân Tích Lỗi**: Sử dụng các nhật ký (logs) có cấu trúc trong `logs/` để xác định lý do tại sao agent thất bại (ảo giác, lỗi phân tích cú pháp).
5.  **Chấm Điểm & Điểm Thưởng**: Theo dõi [SCORING.md](file:///home/vuvanhoc/Study/Applied_AI_Talent/3_Day/Day-3-Lab-Chatbot-vs-react-agent/SCORING.md) để tối đa hóa điểm số của bạn và khám phá các chỉ số thưởng.

## 🛠️ Cách Sử Dụng Bản Mẫu Này
Mã nguồn này được thiết kế như một **Nguyên mẫu Mức Sản xuất (Production Prototype)**. Nó bao gồm:
- **Đo lường từ xa (Telemetry)**: Mọi hành động đều được ghi lại ở định dạng JSON để phân tích sau này.
- **Mô hình Nhà Cung Cấp (Provider Pattern) Mạnh Mẽ**: Dễ dàng mở rộng cho bất kỳ API LLM nào.
- **Bộ khung sạch sẽ**: Tập trung vào logic quan trọng nhất—quá trình suy luận của agent.

---

