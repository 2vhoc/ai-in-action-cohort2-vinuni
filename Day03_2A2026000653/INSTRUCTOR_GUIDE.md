# Hướng Dẫn Dành Cho Giảng Viên: Bài Thực Hành 3 - Từ Chatbot đến Agent ReAct

Hướng dẫn này được thiết kế cho giảng viên để dẫn dắt một buổi thực hành chuyên sâu kéo dài 240 phút (4 giờ). Mục tiêu là chuyển sinh viên từ việc "viết mã chạy được" sang "xây dựng hệ thống có khả năng suy luận và phát triển."

---

## 🎯 Mục Tiêu Học Tập Cốt Lõi
1.  **Cơ chế ReAct**: Hiểu chu trình của *Suy nghĩ -> Hành động -> Quan sát* (Thought -> Action -> Observation).
2.  **Khả năng quan sát trong Công nghiệp**: Học cách gỡ lỗi "bộ não" của LLM bằng cách sử dụng nhật ký JSON có cấu trúc.
3.  **Cải thiện lặp lại**: Cải thiện hiệu suất bằng cách chẩn đoán các dấu vết lỗi, thay vì chỉ đoán các prompt.

---

## ⏱️ Trình Tự Thời Gian & Tiến Trình

### 01. Phần Mở Đầu: Tại sao lại là Agent? (15 phút)
- **Demo**: Cho thấy một chatbot đơn giản thất bại trong một truy vấn gồm nhiều bước (ví dụ: "Tìm giá rẻ nhất và tính tổng chi phí với 10% thuế").
- **Điểm sáng cốt lõi**: Chatbot giỏi giao tiếp; Agent giỏi *hành động*.

### 02. Giai Đoạn 1: Thiết Kế Công Cụ (30 phút)
- **Hoạt động**: Sinh viên định nghĩa các công cụ trong thư mục `src/tools/`.
- **Điểm giảng dạy**: Nhấn mạnh tầm quan trọng của **Mô tả công cụ** (Tool Descriptions). Một LLM chỉ biết một công cụ thông qua mô tả chuỗi của nó.
- **Ví dụ**: So sánh một mô tả mơ hồ ("Tính thuế") với một mô tả chính xác ("Tính 10% thuế VAT chỉ cho các quốc gia EU, nhận vào một số thực (float)").

### 03. Giai Đoạn 2: Chatbot Cơ Bản (30 phút)
- **Hoạt động**: Chạy `chatbot.py` với các trường hợp kiểm thử phức tạp.
- **Quan sát**: Nhiều sinh viên sẽ cố gắng "thiết kế prompt" cho chatbot để giải quyết các vấn đề gồm nhiều bước. Hãy để họ thất bại. Điều này tạo tiền đề cho ReAct.

### 04. Giai Đoạn 3: Xây Dựng Agent v1 (60 phút) - Phần Thực Hành Cốt Lõi
- **Hoạt động**: Triển khai `agent/agent.py`.
- **Vai trò của Giảng viên**: Trợ giúp với Regex/Phân tích cú pháp JSON (điểm nghẽn phổ biến nhất). Đảm bảo họ hiểu rằng `Quan sát` (Observation) phải được đưa trở lại vào prompt cho bước tiếp theo.

### 05. Giai Đoạn 4: Phân Tích Lỗi (45 phút) - QUAN TRỌNG
- **Hoạt động**: Mở thư mục `logs/`. Tìm kiếm `LOG_EVENT: LLM_METRIC`.
- **Trường hợp giảng dạy**: Tìm một trường hợp mà agent chọn sai công cụ hoặc ảo giác ra các tham số.
- **Khắc phục**: Hướng dẫn sinh viên cập nhật system prompt (v1 -> v2) hoặc thông số công cụ của họ dựa trên *những thực tế này*, chứ không phải dựa trên trực giác.

### 06. Giai Đoạn 5: Đánh Giá Nhóm (30 phút)
- **Hoạt động**: Chạy toàn bộ bộ kiểm thử. Tạo các bảng cho `GROUP_REPORT`.
- **Thảo luận**: Tại sao Agent thắng trong các kịch bản có nhiều bước? Tại sao Chatbot thắng trong các câu hỏi và đáp (Q&A) đơn giản?

---

## 💡 Mẹo & Ví Dụ Giảng Dạy

### 🏦 Kịch Bản Khuyên Dùng: "Trợ Lý Thương Mại Điện Tử Thông Minh"
- **Công cụ 1**: `check_stock(item_name)` -> Trả về số lượng có sẵn.
- **Công cụ 2**: `get_discount(coupon_code)` -> Trả về phần trăm giảm giá.
- **Công cụ 3**: `calc_shipping(weight, destination)` -> Trả về chi phí vận chuyển.
- **Trường hợp Kiểm thử**: "Tôi muốn mua 2 chiếc iPhone bằng mã 'WINNER' và chuyển hàng đến Hà Nội. Tổng giá là bao nhiêu?"

### ⚠️ Những Cạm Bẫy Phổ Biến Cần Chú Ý
1.  **Vòng Lặp Vô Tận**: Agent lặp lại cùng một "Suy nghĩ" mãi mãi.
    - *Khắc phục*: Kiểm tra cách triển khai `max_steps` và cách nhận diện "Câu trả lời cuối cùng" (Final Answer).
2.  **Lỗi JSON**: LLM xuất ra các dấu backtick (dấu phẩy ngược) markdown (ví dụ: ```json ... ```) mà trình phân tích cú pháp có thể bỏ qua.
    - *Khắc phục*: Dạy sinh viên sử dụng phương pháp trích xuất mạnh mẽ hoặc chỉ thị cụ thể cho LLM để "Chỉ xuất JSON thô."
3.  **Quan Sát Trống (Empty Observations)**: Một công cụ trả về "Không tìm thấy dữ liệu".
    - *Khắc phục*: Agent phản ứng như thế nào với thất bại? Nó có thử một công cụ khác hay bỏ cuộc?

---

## 📈 Chỉ Số Thành Công cho Giảng Viên
Bài thực hành của bạn thành công nếu:
- Sinh viên có thể cho bạn thấy một **Dấu vết Thất bại** (Failed Trace) và giải thích *tại sao* nó thất bại.
- Sinh viên có thể chứng minh **Chuyển đổi Nhà cung cấp** (Provider Switching) (OpenAI -> Gemini) và so sánh độ trễ.
- Mỗi sinh viên đều có một **Báo cáo Cá nhân** phản ánh những đóng góp kỹ thuật cá nhân.

---

*“Trong thế giới AI, dấu vết là sự thật. Hãy dạy họ đọc nhật ký.”*
